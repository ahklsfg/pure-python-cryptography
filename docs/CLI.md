# Local file tool

Use `python -m cse242crypto.cli` to open the interactive file prompt, or run a command from a terminal. Use `python -m cse242crypto.gui` for the desktop interface.

| Command | Input | Output |
| --- | --- | --- |
| `protect sample.txt` | Original file, including a zero-byte file | `sample.txt.enc`, `sample.txt.hmac`, `sample.txt.sig`, and a digest and progress summary |
| `verify sample.txt` | Original file and its three siblings | Result for HMAC, RSA signature and encrypted copy |
| `decrypt sample.txt.enc` | Encrypted file and both authentication siblings | `sample.txt.dec` after checking the plaintext HMAC and signature |
| `keygen` | Optional `--regen` to replace the key set | New key files or confirmation that the existing set is valid |

Put the global `--keys DIRECTORY` option before the command to select a different key directory. The default is `keys/`. Protection generates a missing set on first use. Back up existing keys before explicit regeneration. Use `--force` on protect or decrypt to replace existing outputs.

The encrypted envelope uses `CSE2`, version byte `01`, a fresh 16-byte IV and PKCS#7-padded AES-128-CBC ciphertext. The tag is 64 lowercase hexadecimal characters plus a newline. The signature contains raw RSA bytes. Both checks authenticate the original plaintext. The public and private RSA records use hexadecimal JSON fields. The AES and HMAC keys are independent 16- and 32-byte files.

Exit status is 0 on success, 1 for an integrity failure, or 2 for usage, filesystem or key errors. Missing files, directories supplied as input and permission errors are reported by the OS. Decryption reports a generic verification failure for malformed ciphertext or failed authentication.

This is an educational, local-file format. It uses in-memory operations, and its Python code and plaintext-authentication design are unsuitable for production or remote decryption services.
