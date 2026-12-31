"""Runtime tests for output/receipt transactional publication."""
from pathlib import Path
import os
import tempfile
from unittest import mock

from output_guard import publish_verified_outputs


def main() -> None:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td); staged = root / "stage.bin"; output = root / "out.bin"; receipt = root / "out.bin.json"
        staged.write_bytes(b"verified-output")
        publish_verified_outputs([staged], [output], receipt, b'{"output_sha256":"ok"}', lambda p: p.read_bytes())
        assert output.read_bytes() == b"verified-output"
        assert receipt.read_bytes() == b'{"output_sha256":"ok"}'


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


    print("PASS output/receipt transaction, late collision rollback, verification failure, and existing receipt preservation")


if __name__ == "__main__": main()
