"""PyInstaller entry point for the command-line executable."""

from cse242crypto.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
