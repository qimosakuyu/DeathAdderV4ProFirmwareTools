"""Pure-stdlib regression tests for safe output creation."""
from pathlib import Path
import tempfile
import sys

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from build_dav4_offline import build_dav4_rollback_offline, build_dav4_threshold_offline


def main() -> None:
    missing_official = Path("missing-official-updater.exe")
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)

        rollback = root / "existing-rollback.suit2.bin"
        rollback_sentinel = b"preserve-rollback"
        rollback.write_bytes(rollback_sentinel)
        try:
            build_dav4_rollback_offline(missing_official, out_path=rollback)
        except FileExistsError:
            pass
        else:
            raise AssertionError("rollback builder must refuse an existing output")
        assert rollback.read_bytes() == rollback_sentinel

        threshold = root / "existing-threshold.suit2.bin"
        threshold_sentinel = b"preserve-threshold"
        threshold.write_bytes(threshold_sentinel)
        try:
            build_dav4_threshold_offline(missing_official, low=3200, high=12000, out_path=threshold)
        except FileExistsError:
            pass
        else:
            raise AssertionError("threshold builder must refuse an existing output")
        assert threshold.read_bytes() == threshold_sentinel

        receipt_target = root / "new-threshold.suit2.bin"
        receipt = receipt_target.with_suffix(receipt_target.suffix + ".json")
        receipt_sentinel = b"preserve-receipt"
        receipt.write_bytes(receipt_sentinel)
        try:
            build_dav4_threshold_offline(missing_official, low=3200, high=12000, out_path=receipt_target)
        except FileExistsError:
            pass
        else:
            raise AssertionError("threshold builder must refuse an existing receipt")
        assert not receipt_target.exists()
        assert receipt.read_bytes() == receipt_sentinel

    print("PASS output/receipt no-overwrite guards (existing artifacts preserved)")


if __name__ == "__main__":
    main()
