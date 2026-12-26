"""Run the file protection demo in temporary local storage."""

from pathlib import Path
from tempfile import TemporaryDirectory

from cse242crypto.cli import main


def demo():
    with TemporaryDirectory(prefix="cse242-demo-") as directory:
        root = Path(directory)
        keys = root / "keys"
        source = root / "sample.txt"
        source.write_bytes(b"CSE242 local file protection demo\n")
        prefix = ["--keys", str(keys)]
        for command in (["protect", str(source)], ["verify", str(source)],
                        ["decrypt", str(source) + ".enc"]):
            status = main(prefix + command)
            if status:
                raise SystemExit(status)
        if (root / "sample.txt.dec").read_bytes() != source.read_bytes():
            raise SystemExit("Decrypted file differs from the original")
        for suffix in ("", ".enc", ".hmac", ".sig"):
            artifact = Path(str(source) + suffix)
            original = artifact.read_bytes()
            artifact.write_bytes(bytes([original[0] ^ 1]) + original[1:])
            print(f"\nTamper {artifact.name}")
            status = main(prefix + ["verify", str(source)])
            artifact.write_bytes(original)
            if status != 1:
                raise SystemExit(f"Expected verification failure, got {status}")
        print("\nAll four tamper cases detected.")


if __name__ == "__main__":
    demo()
