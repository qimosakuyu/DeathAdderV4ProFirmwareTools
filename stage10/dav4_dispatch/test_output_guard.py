"""Runtime tests for output/receipt transactional publication."""
from pathlib import Path
import json
import os
import tempfile
from unittest import mock

from output_guard import publish_verified_outputs
import build_dav4_offline as dav4_builder


def main() -> None:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td); staged = root / "stage.bin"; output = root / "out.bin"; receipt = root / "out.bin.json"
        staged.write_bytes(b"verified-output")
        publish_verified_outputs([staged], [output], receipt, b'{"output_sha256":"ok"}', lambda p: p.read_bytes())
        assert output.read_bytes() == b"verified-output"
        receipt_doc = json.loads(receipt.read_text(encoding="utf-8"))
        assert receipt_doc["status"] == "VERIFIED_COMPLETE"
        assert receipt_doc["artifacts"][0]["name"] == output.name
        assert receipt_doc["artifacts"][0]["sha256"] == __import__("hashlib").sha256(output.read_bytes()).hexdigest()


    with tempfile.TemporaryDirectory() as td:
        root = Path(td); staged = root / "stage.bin"; output = root / "out.bin"; receipt = root / "out.bin.json"
        staged.write_bytes(b"verified-output"); sentinel = b"preexisting-receipt"
        real_link = os.link
        def collide_receipt(src, dst):
            if Path(dst) == receipt:
                receipt.write_bytes(sentinel)
                raise FileExistsError("simulated receipt collision after output publication")
            return real_link(src, dst)
        try:
            with mock.patch("output_guard.os.link", side_effect=collide_receipt):
                publish_verified_outputs([staged], [output], receipt, b"new-receipt", lambda p: p.read_bytes())
        except FileExistsError: pass
        else: raise AssertionError("receipt collision must abort output/receipt transaction")
        assert not output.exists(), "owned output must be rolled back when receipt publication fails"
        assert receipt.read_bytes() == sentinel, "late receipt collision must be preserved"


    with tempfile.TemporaryDirectory() as td:
        root = Path(td); staged = root / "stage.bin"; output = root / "out.bin"; receipt = root / "out.bin.json"
        staged.write_bytes(b"bad")
        try:
            publish_verified_outputs([staged], [output], receipt, b"receipt", lambda p: (_ for _ in ()).throw(ValueError("verification failure")))
        except ValueError: pass
        else: raise AssertionError("verification failure must block publication")
        assert not output.exists() and not receipt.exists()


    with tempfile.TemporaryDirectory() as td:
        root = Path(td); staged = root / "stage.bin"; output = root / "out.bin"; receipt = root / "out.bin.json"
        staged.write_bytes(b"candidate"); receipt.write_bytes(b"existing")
        try: publish_verified_outputs([staged], [output], receipt, b"new", lambda p: p.read_bytes())
        except FileExistsError: pass
        else: raise AssertionError("existing receipt must block publication")
        assert not output.exists() and receipt.read_bytes() == b"existing"


    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        staged = root / "stage-race.bin"
        output = root / "out-race.bin"
        receipt = root / "out-race.bin.json"
        staged.write_bytes(b"owned-stage")
        sentinel = b"external-replacement"
        real_link = os.link

        def link_then_replace(src, dst):
            real_link(src, dst)
            if Path(dst) == output:
                Path(dst).unlink()
                Path(dst).write_bytes(sentinel)
                raise OSError("injected post-link replacement")

        try:
            with mock.patch("output_guard.os.link", side_effect=link_then_replace):
                publish_verified_outputs([staged], [output], receipt, b"receipt", lambda p: p.read_bytes())
        except OSError:
            pass
        else:
            raise AssertionError("post-link replacement injection must fail publication")
        assert output.read_bytes() == sentinel, "external replacement must be preserved"
        assert not receipt.exists()

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        staged = root / "stage-lstat.bin"
        output = root / "out-lstat.bin"
        receipt = root / "out-lstat.bin.json"
        staged.write_bytes(b"owned-stage")
        real_identity = __import__("output_guard")._regular_identity
        failed = {"done": False}

        def fail_first_output_identity(path):
            if Path(path) == output and not failed["done"]:
                failed["done"] = True
                raise OSError("injected identity read failure")
            return real_identity(path)

        try:
            with mock.patch("output_guard._regular_identity", side_effect=fail_first_output_identity):
                publish_verified_outputs([staged], [output], receipt, b"receipt", lambda p: p.read_bytes())
        except OSError:
            pass
        else:
            raise AssertionError("post-link identity read failure must abort publication")
        assert failed["done"]
        assert not output.exists(), "pre-registered staged identity must allow rollback"
        assert not receipt.exists()


    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        output = root / "rollback.suit2.bin"
        payload = b"offline-stock-suit2-fixture"
        report = {"integrity_ok": True, "matches_stock_suit2": True}
        with mock.patch.object(dav4_builder, "extract_suit2", return_value=payload), \
             mock.patch.object(dav4_builder, "audit_suit2", return_value=report):
            result = dav4_builder.build_dav4_rollback_offline(root / "fixture-official.exe", output)
        receipt = output.with_suffix(output.suffix + ".json")
        assert output.read_bytes() == payload
        receipt_doc = json.loads(receipt.read_text(encoding="utf-8"))
        assert receipt_doc["mode"] == "rollback"
        assert receipt_doc["output_sha256"] == result["output_sha256"]
        assert receipt_doc["output_size"] == len(payload)


    # R4 P0 regressions: marker binds final bytes; consumers rehash at use time.
    import json
    import warnings
    from output_guard import verify_completion_manifest

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        staged = root / "stage-final.bin"
        final = root / "final.bin"
        marker = root / "complete.json"
        staged.write_bytes(b"R4-manifest-bound-output")
        status = publish_verified_outputs(
            [staged], [final], marker, b'{"build_id":"R4-test"}',
            lambda path: path.read_bytes(),
        )
        assert status == "VERIFIED_COMPLETE"
        payload = json.loads(marker.read_text(encoding="utf-8"))
        assert payload["status"] == "VERIFIED_COMPLETE"
        assert payload["manifest_version"] == 1
        assert payload["artifacts"] == [{
            "name": final.name,
            "size_bytes": len(staged.read_bytes()),
            "sha256": __import__("hashlib").sha256(staged.read_bytes()).hexdigest(),
        }]
        assert verify_completion_manifest(marker, [final]) is True
        final.write_bytes(b"tampered-after-commit")
        try:
            verify_completion_manifest(marker, [final])
        except RuntimeError:
            pass
        else:
            raise AssertionError("consumer verification must reject outputs changed after commit")

    # A replacement between pre-commit validation and marker publication must
    # abort and preserve the external replacement instead of certifying it.
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        staged = root / "stage-race.bin"
        final = root / "final-race.bin"
        marker = root / "race-complete.json"
        staged.write_bytes(b"owned-output")
        sentinel = b"external-late-replacement"
        real_link = os.link

        def replace_before_marker(src, dst):
            if Path(dst) == marker:
                final.unlink()
                final.write_bytes(sentinel)
            return real_link(src, dst)

        try:
            with mock.patch("output_guard.os.link", side_effect=replace_before_marker):
                publish_verified_outputs([staged], [final], marker, b'{"status":"PENDING"}', lambda p: p.read_bytes())
        except RuntimeError:
            pass
        else:
            raise AssertionError("late output replacement must abort completion")
        assert final.read_bytes() == sentinel
        assert not marker.exists()

    # If another actor wins the name with a hard link to the same staged inode,
    # the failed link attempt must not make that directory entry rollback-owned.
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        staged = root / "stage-collision.bin"
        final = root / "final-collision.bin"
        marker = root / "collision-complete.json"
        staged.write_bytes(b"staged")
        real_link = os.link

        def same_inode_collision(src, dst):
            if Path(dst) == final:
                real_link(src, dst)  # injected competing actor creates this link
                raise FileExistsError("injected same-inode name collision")
            return real_link(src, dst)

        try:
            with mock.patch("output_guard.os.link", side_effect=same_inode_collision):
                publish_verified_outputs([staged], [final], marker, b'{"status":"PENDING"}', lambda p: p.read_bytes())
        except FileExistsError:
            pass
        else:
            raise AssertionError("same-inode collision must abort publication")
        assert final.exists() and os.stat(final).st_ino == os.stat(staged).st_ino
        assert not marker.exists()

    # Cleanup after a valid commit is a warning state, not a false build failure.
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        staged = root / "stage-cleanup.bin"
        final = root / "final-cleanup.bin"
        marker = root / "cleanup-complete.json"
        staged.write_bytes(b"committed-output")
        real_cleanup = __import__("output_guard").cleanup_owned_temp

        def fail_marker_temp_cleanup(path, identity):
            if Path(path).name.startswith(".cleanup-complete.json."):
                raise OSError("injected marker-temp cleanup failure")
            return real_cleanup(path, identity)

        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            with mock.patch("output_guard.cleanup_owned_temp", side_effect=fail_marker_temp_cleanup):
                status = publish_verified_outputs(
                    [staged], [final], marker, b'{"status":"PENDING"}',
                    lambda path: path.read_bytes(),
                )
        assert status == "COMMITTED_CLEANUP_WARNING"
        assert marker.exists() and final.exists()
        assert verify_completion_manifest(marker, [final]) is True
        assert any("COMMITTED_CLEANUP_WARNING" in str(item.message) for item in caught)

    print("PASS output/receipt transaction, late collision rollback, verification failure, and existing receipt preservation")


if __name__ == "__main__": main()
