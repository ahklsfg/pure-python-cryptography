"""Command-line entry point for the CSE242 local file tool."""

import argparse
from pathlib import Path
import sys

from . import filetool

__all__ = ["main"]


def _parser():
    parser = argparse.ArgumentParser(description="CSE242 local file protection")
    parser.add_argument("--keys", type=Path, default=Path("keys"), help="key directory")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("protect", "verify", "decrypt"):
        command = commands.add_parser(name)
        command.add_argument("file", type=Path)
        if name != "verify":
            command.add_argument("--force", action="store_true", help="replace existing outputs")
    keygen = commands.add_parser("keygen")
    keygen.add_argument("--regen", action="store_true", help="replace the existing key set")
    return parser


def main(argv=None):
    """Run the CLI and return its process exit status."""
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        try:
            name = input("Enter file name: ").strip()
        except EOFError:
            name = ""
        if not name:
            print("A file name is required.", file=sys.stderr)
            return 2
        argv = ["protect", "--", name]
    options = _parser().parse_args(argv)
    try:
        if options.command == "protect":
            result = filetool.protect(
                options.file, options.keys, force=options.force,
                progress=lambda message: print(message, file=sys.stderr, flush=True),
            )
            print(f"SHA-256: {result.digest.hex()}\nHMAC: {result.tag.hex()}")
            print(f"{result.size} bytes, {result.signature_size}-byte signature, {result.elapsed:.2f} s")
        elif options.command == "verify":
            result = filetool.verify(options.file, options.keys)
            for name, passed in (
                ("HMAC", result.hmac_ok), ("RSA signature", result.signature_ok),
                ("Encrypted copy", result.ciphertext_ok),
            ):
                print(f"{name}: {'OK' if passed else 'FAIL'}")
            return 0 if result.ok else 1
        elif options.command == "decrypt":
            print(filetool.decrypt(options.file, options.keys, force=options.force))
        else:
            created = filetool.keygen(options.keys, regen=options.regen)
            print("Keys generated." if created else "Existing keys validated.")
    except filetool.VerificationError as error:
        print(error, file=sys.stderr)
        return 1
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
