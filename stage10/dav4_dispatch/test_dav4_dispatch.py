"""Offline verification suite for DeathAdder V4 Pro (00BE) Stage 10 SUIT & DFP1 patch pack.
No Frame Sync. Never runs the official updater, never touches USB/HID, never modifies the stock file.
"""
from __future__ import annotations

import argparse
import os
import struct
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from dav4.engine import UPDATER_SHA256
from suit_audit import STOCK_SUIT2_SHA256, audit_suit2, extract_suit2, sha256_hex
from build_dav4_offline import _replace_exact, build_dav4_rollback_offline, build_dav4_threshold_offline
from make_dav4_patch import HDR, apply_dfp, delta
from apply_dav4_patch import apply_patch_file
from dav4_radio_recon import recon_radio

DEFAULT_FILENAME = "DeathAdderV4Pro_00BF00BE_FirmwareUpdater_v1.21.00_r1.exe"


def _resolve_official(cli_val: str | None) -> Path:
    if cli_val:
        return Path(cli_val)
    if os.environ.get("DAV4_STOCK"):
        return Path(os.environ["DAV4_STOCK"])
    if os.environ.get("RAZER_STOCK_DIR"):
        cand = Path(os.environ["RAZER_STOCK_DIR"]) / DEFAULT_FILENAME
        if cand.is_file():
            return cand
    return Path.home() / "Downloads" / DEFAULT_FILENAME


def main() -> None:
    ap = argparse.ArgumentParser(description="Offline verification suite for DeathAdder V4 Pro SUIT/DFP1")
    ap.add_argument("--official", default=None, help="Path to stock DeathAdder V4 Pro v1.21.00_r1 updater EXE")
    args = ap.parse_args()
    official = _resolve_official(args.official)
    if not official.exists():
        raise SystemExit(f"Missing stock updater (set DAV4_STOCK): {official}")

    before_sha = sha256_hex(official.read_bytes())
    assert before_sha == UPDATER_SHA256, f"Stock updater SHA mismatch: {before_sha}"

    # Case 1: Full read-only SUIT envelope audit
    suit2 = extract_suit2(official)
    audit = audit_suit2(suit2)
    assert audit["integrity_ok"] is True
    assert audit["matches_stock_suit2"] is True
    assert audit["outer_cose_sign1"] is None
    assert audit["components"]["#radio"]["cose_sign1"] is None
    assert audit["components"]["#application"]["cose_sign1"] is None
    top_cose = audit["components"]["#top"]["cose_sign1"]
    assert top_cose is not None and top_cose["alg"] == -8 and top_cose["signature_len"] == 64
    assert top_cose["kid_hex"] == "1a4000bb00"
    assert audit["components"]["#top"]["references_radio_auth"] is False
    assert audit["components"]["#top"]["references_app_auth"] is False
    print("PASS Case 1: SUIT2 trust-chain audit (#top Ed25519 kid=1a4000bb00, outer/#radio unsigned SHA-256 chain)")

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)

        # Case 2: Byte-identical stock rollback snapshot
        rb_path = td / "dav4_rollback.suit2.bin"
        rb = build_dav4_rollback_offline(official, out_path=rb_path)
        assert rb["byte_identical_to_stock"] is True
        assert rb["top_ed25519_signature_verified_cryptographically"] is False
        assert rb["output_sha256"] == STOCK_SUIT2_SHA256
        assert sha256_hex(rb_path.read_bytes()) == STOCK_SUIT2_SHA256
        rollback_before = rb_path.read_bytes()
        try:
            build_dav4_rollback_offline(official, out_path=rb_path)
        except FileExistsError:
            pass
        else:
            raise AssertionError("rollback builder must refuse an existing output path")
        assert rb_path.read_bytes() == rollback_before, "existing rollback output was modified"
        print(f"PASS Case 2: Stock rollback Suit2FWData round-trip exact ({STOCK_SUIT2_SHA256[:16]}...)")

        # Case 3: Dual-threshold patch (3200/12000) + full SUIT digest-chain re-seal
        th_path = td / "dav4_3200_12000.suit2.bin"
        th = build_dav4_threshold_offline(official, low=3200, high=12000, out_path=th_path)
        assert th["audit"]["integrity_ok"] is True
        assert th["app_unchanged"] is True
        assert th["top_ed25519_unchanged"] is True
        assert th["top_ed25519_signature_verified_cryptographically"] is False
        assert th["radio_bytes_changed"] == 48
        assert th["output_size"] == len(suit2)
        assert th["audit"]["components"]["#radio"]["payload_sha256_count_in_manifest"] == 3
        assert sha256_hex(th_path.read_bytes()) == th["output_sha256"]
        receipt_path = th_path.with_suffix(th_path.suffix + ".json")
        output_before, receipt_before = th_path.read_bytes(), receipt_path.read_bytes()
        try:
            build_dav4_threshold_offline(official, low=3200, high=12000, out_path=th_path)
        except FileExistsError:
            pass
        else:
            raise AssertionError("threshold builder must refuse an existing output path")
        assert th_path.read_bytes() == output_before and receipt_path.read_bytes() == receipt_before, "existing output/receipt was modified"
        collision_out = td / "receipt_collision.suit2.bin"
        collision_receipt = collision_out.with_suffix(collision_out.suffix + ".json")
        collision_receipt.write_bytes(b"preserve-existing-receipt")
        try:
            build_dav4_threshold_offline(official, low=3200, high=12000, out_path=collision_out)
        except FileExistsError:
            pass
        else:
            raise AssertionError("threshold builder must refuse an existing receipt path")
        assert not collision_out.exists() and collision_receipt.read_bytes() == b"preserve-existing-receipt"
        print(
            f"PASS Case 3: Threshold 3200/12000 SUIT2 rebuilt & verified "
            f"(radio_diff=48B, #application & #top Ed25519 untouched, sha256={th['output_sha256'][:16]}...)"
        )

        # Case 4: Second distinct threshold pair (2000/16000)
        th2 = build_dav4_threshold_offline(official, low=2000, high=16000)
        assert th2["audit"]["integrity_ok"] is True
        assert th2["output_sha256"] != th["output_sha256"]
        assert th2["top_ed25519_unchanged"] is True
        assert th2["top_ed25519_signature_verified_cryptographically"] is False
        print(f"PASS Case 4: Threshold 2000/16000 SUIT2 rebuilt & verified (sha256={th2['output_sha256'][:16]}...)")

        # Case 5: Negative boundaries (unencodable CMP.W immediate, inverted range, tampered payload)
        for bad_low, bad_high in ((5000, 10000), (12000, 3200), (0, 10000), (4000, 70000)):
            try:
                build_dav4_threshold_offline(official, low=bad_low, high=bad_high)
                raise AssertionError(f"Expected ValueError for {bad_low}/{bad_high}")
            except ValueError:
                pass
        tampered = bytearray(suit2)
        tampered[-10] ^= 0xFF
        assert audit_suit2(bytes(tampered))["integrity_ok"] is False
        print("PASS Case 5: Negative bounds (5000/10000, inverted, OOB) & tampered #sysctrl SUIT2 rejected")

        # Case 6: DFP1 rollback.dfp clean-room delta round-trip
        rb_dfp_bytes = delta(suit2, rb_path.read_bytes())
        assert apply_dfp(suit2, rb_dfp_bytes) == suit2
        rb_dfp_path = td / "rollback.dfp"
        rb_dfp_path.write_bytes(rb_dfp_bytes)
        rb_out = td / "rb_from_dfp.suit2.bin"
        rb_res = apply_patch_file(official, rb_dfp_path, rb_out, expected_out_sha256=STOCK_SUIT2_SHA256)
        assert rb_res["output_sha256"] == STOCK_SUIT2_SHA256
        assert rb_res["top_ed25519_signature_verified_cryptographically"] is False
        print(f"PASS Case 6: DFP1 rollback.dfp exact round-trip ({len(rb_dfp_bytes)} B, sha256={rb_res['patch_sha256'][:16]}...)")

        # Case 7: DFP1 threshold_3200_12000.dfp clean-room delta round-trip + tamper reject
        th_dfp_bytes = delta(suit2, th_path.read_bytes())
        assert apply_dfp(suit2, th_dfp_bytes) == th_path.read_bytes()
        th_dfp_path = td / "threshold_3200_12000.dfp"
        th_dfp_path.write_bytes(th_dfp_bytes)
        th_out = td / "th_from_dfp.suit2.bin"
        th_res = apply_patch_file(official, th_dfp_path, th_out, expected_out_sha256=th["output_sha256"])
        assert th_res["audit_integrity_ok"] is True and th_res["top_ed25519_unchanged"] is True
        assert th_res["top_ed25519_signature_verified_cryptographically"] is False
        bad_dfp = bytearray(th_dfp_bytes)
        bad_dfp[-1] ^= 0xFF
        try:
            apply_dfp(suit2, bytes(bad_dfp))
            raise AssertionError("Tampered DFP1 must fail")
        except ValueError:
            pass
        print(f"PASS Case 7: DFP1 threshold_3200_12000.dfp round-trip & tamper reject ({len(th_dfp_bytes)} B, sha256={th_res['patch_sha256'][:16]}...)")

        # Case 8: #radio layout & nRF54H20 recon (no Frame Sync)
        rec = recon_radio(official)
        assert rec["dispatch_status"]["frame_sync_included"] is False
        assert rec["radio"]["model_string_va"] == "0xe09bdd4"
        assert rec["radio"]["trailing_unused_bytes_in_slot"] == 0x00076000 - 201412
        assert all(int(va, 16) % 2 == 0 for va in rec["radio"]["cmp_r0_0b_hits"])
        assert "file://nrf54h20_sysctl_v4.2.3.bin" in rec["platform_evidence"]["sysctl_files"]
        print(f"PASS Case 8: nRF54H20 #radio recon (slot_free={rec['radio']['trailing_unused_bytes_in_slot']} B, frame_sync=False)")

        # Case 10: DFP1 resource bound, first-anchor collisions and replacement ambiguity
        collision_src = (b"0123456789abcdef" + b"X" * 16) * 4
        collision_dst = collision_src[:40] + b"collision-roundtrip" + collision_src[40:]
        collision_patch = delta(collision_src, collision_dst)
        assert apply_dfp(collision_src, collision_patch) == collision_dst
        assert delta(collision_src, collision_dst) == collision_patch
        magic, slen, dlen, s_sha, d_sha = HDR.unpack_from(collision_patch, 0)
        malformed = HDR.pack(magic, slen, len(collision_src) * 4 + 4097,
                             s_sha, d_sha) + collision_patch[HDR.size:]
        try:
            apply_dfp(collision_src, malformed)
            raise AssertionError("Oversized DFP1 destination length must fail")
        except ValueError as exc:
            assert "safety bound" in str(exc)
        try:
            _replace_exact(b"AA--AA", b"AA", b"BB", "ambiguity test")
            raise AssertionError("Ambiguous replacement count must fail")
        except ValueError as exc:
            assert "expected exactly 1" in str(exc)
        print("PASS Case 10: DFP1 dlen bound, collision round-trip and ambiguous replacement reject")

    # Case 9: Stock updater strictly untouched
    after_sha = sha256_hex(official.read_bytes())
    assert after_sha == UPDATER_SHA256
    print("PASS Case 9: Stock updater EXE remained 100% unmodified")
    print("PASS ALL STAGE 10 DAV4 DISPATCH: 10 cases green (offline SUIT + DFP1 research only, no Frame Sync, no real hardware)")


if __name__ == "__main__":
    main()
