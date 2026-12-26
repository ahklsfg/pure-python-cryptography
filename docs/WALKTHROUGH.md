# CSE242 walkthrough and demo guide

This package implements educational cryptography in Python. Use this guide to trace a file through the application, explain the functions at the oral demo, and reproduce the correctness checks. The required CLI and the Tk desktop GUI use the same Python implementation.

## 1. Repository map

| Path | Responsibility |
| --- | --- |
| [cse242crypto/](../cse242crypto/) | Runtime library, file workflow, CLI and desktop GUI |
| [tests/](../tests/) | Published vectors, independent comparisons, round trips, boundary cases and course compliance checks |
| [tests/vectors/](../tests/vectors/) | JSON inputs and expected outputs, each carrying a source identifier |
| [tools/](../tools/) | Reference comparison, tamper demo, test reporting and PDF compilation |
| [bench/](../bench/) | Prime generation and algorithm timing scripts |
| [docs/](.) | File format, demo, citations, test results and the scientific report |
| [pyproject.toml](../pyproject.toml) | Python version requirement and the installed CLI and GUI commands |
| [.github/workflows/ci.yml](../.github/workflows/ci.yml) | Linux tests on Python 3.10 and 3.12 and a Windows CLI job |

```mermaid
flowchart LR
    CLI[Command line] --> Files[Shared filetool]
    GUI[Tk desktop application] --> Files
    Files --> Modes[AES-CBC]
    Files --> MAC[HMAC-SHA256]
    Files --> Hash[SHA-256]
    Files --> RSA[RSA signatures]
    Modes --> AES[AES-128 block cipher]
    AES --> GF[GF 256 arithmetic]
    MAC --> Hash
    RSA --> Hash
    RSA --> NT[Integer number theory]
    CTR[AES-CTR library API] --> AES
```

## 2. Install and run

Use Python 3.10 or newer. From the repository root on macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m pip install -r requirements-dev.txt
```

On Windows PowerShell, run `py -m venv .venv`, then `.venv\Scripts\Activate.ps1` and the same two pip commands. The development install supplies pytest and the comparison libraries. The application itself uses the Python standard library. For the GUI, run `python -m tkinter` to check that Tk and a graphical display are available.

### CLI

```bash
printf 'CSE242 demo file\n' > sample.txt
python -m cse242crypto.cli --keys keys/demo protect sample.txt
python -m cse242crypto.cli --keys keys/demo verify sample.txt
python -m cse242crypto.cli --keys keys/demo decrypt sample.txt.enc
python -c "from pathlib import Path; assert Path('sample.txt').read_bytes() == Path('sample.txt.dec').read_bytes()"
```

The global `--keys` option goes before the command. The installed `cse242crypto` command is equivalent to `python -m cse242crypto.cli`. Running it without arguments prompts for a filename. `keygen` creates a key set and `keygen --regen` explicitly replaces it. Protect and decrypt require `--force` to replace existing outputs.

### GUI

Run `python -m cse242crypto.gui` or `cse242crypto-gui` from a graphical session. Browse to the original file and choose the key directory. Select **Protect** to produce the artifacts, **Verify** with the original still selected, then select the `.enc` file and click **Decrypt**. Key generation can take a few seconds. The GUI runs file operations in a worker thread so status can update while the operation runs.

### What a file operation checks

```mermaid
flowchart TD
    Input[Original bytes] --> CBC[AES-CBC with fresh IV]
    Input --> HMAC[HMAC with separate key]
    Input --> SHA[SHA-256]
    SHA --> Sign[RSA sign digest]
    CBC --> Enc[Encrypted envelope]
    HMAC --> Tag[Hexadecimal tag]
    Sign --> Sig[Binary signature]
    Enc --> Recover[Decrypt and remove padding]
    Recover --> Check{HMAC and RSA signature valid?}
    Tag --> Check
    Sig --> Check
    Check -->|Yes| Out[Write recovered file]
    Check -->|No| Error[Return an integrity failure]
```

- `sample.txt.enc` contains magic `CSE2`, version byte `01`, a 16-byte IV, then ciphertext.
- `sample.txt.hmac` contains the lowercase hexadecimal HMAC of the original bytes and a newline.
- `sample.txt.sig` contains the binary RSA signature of the original file's SHA-256 digest.
- `sample.txt.dec` is the recovered copy. Decrypt uses the original tag and signature alongside the envelope and writes recovered bytes only after successful verification.
- `verify sample.txt` checks the file selected by that name against its companions. Editing only `sample.txt.dec` leaves `verify sample.txt` checking the untouched original.

The CLI exits with `0` on success, `1` for integrity failure and `2` for usage, file or key errors. The [format guide](CLI.md) documents the key files and exact command behavior.

## 3. How the functions work

The tables cover the public API and the supporting runtime functions. Underscore-prefixed names are implementation details. Follow the module links to see each function in context.

### Number theory and the AES field

| Function | What it computes |
| --- | --- |
| `egcd(a, b)` | Repeats Euclidean division while updating two pairs of coefficients. Returns `(g, x, y)` where `a*x + b*y == g` and `g` is nonnegative. |
| `modinv(a, m)` | Reduces `a`, then uses the Bézout coefficient from `egcd` when the gcd is one. Raises `ValueError` when no inverse exists or `m < 2`. |
| `modexp(base, exp, mod)` | Scans the exponent bits. Squares the base, multiplies it into the accumulator for set bits, and reduces modulo `mod`. A negative exponent uses the inverse. |
| `is_probable_prime(n, rounds=40)` | Rejects obvious composites with trial division. Factors `n - 1` as an odd number times a power of two. Each Miller–Rabin round tests whether a randomly chosen base proves compositeness. |
| `gen_prime(bits, top_two=False)` | Draws candidates using system randomness, sets the high bit and the odd bit, and repeats until the candidate passes primality testing. RSA requests both high bits to ensure modulus width. |
| `crt(residues, moduli)` | Preserves already-solved congruences by adding a multiple of their combined modulus. A modular inverse computes the multiple needed for the next congruence. |
| `_small_primes(limit)` | Builds small trial divisors with the sieve of Eratosthenes. |
| `xtime(a)`, `_xtime(a)` | Multiply by the polynomial `x`. Shift left and XOR `0x1b` if the original high bit was set. The public wrapper validates the input through `_validate_byte`. |
| `gf_mul(a, b)` | Uses shift-and-add across the eight bits of `b`. Addition in this field is XOR and each shift is an `xtime` step. |
| `gf_inv(a)` | Raises the element to the 254th power in the field by repeated squaring. Zero maps to zero for the AES substitution step. |

A quick trace for the demo: `egcd(240, 46)` gives a gcd of 2, `modinv(3, 11)` gives 4 because `3 × 4 ≡ 1 mod 11`, and `gf_mul(0x57, 0x83)` gives `0xc1` because field arithmetic reduces its polynomial product. [Number theory source](../cse242crypto/numtheory.py) · [Finite-field source](../cse242crypto/gf256.py)

### AES-128 and its modes

```mermaid
flowchart TD
    Key[16-byte key] --> Expand[Expand to eleven round keys]
    Block[16-byte input block] --> Initial[Initial AddRoundKey]
    Expand --> Initial
    Initial --> Full[Nine rounds: SubBytes, ShiftRows, MixColumns, AddRoundKey]
    Full --> Final[Final round: SubBytes, ShiftRows, AddRoundKey]
    Final --> Output[16-byte ciphertext block]
```

| Function | What it computes |
| --- | --- |
| `expand_key(key16)` | Expands four initial 32-bit words to 44 words. Every fourth word gets a byte rotation, S-box substitution, and a round constant generated with `xtime`. Groups of four words form the eleven round keys. |
| `encrypt_block(block16, key16)` | Checks the block length and delegates to `_encrypt_with_schedule`. The state starts with key XOR, runs nine complete rounds, then skips MixColumns in the last round. |
| `decrypt_block(block16, key16)` | Checks the block length and delegates to `_decrypt_with_schedule`. Applies inverse transformations with the round keys in reverse order. |
| `_rotl8`, `_substitute_byte`, `_invert_sbox` | Rotate an eight-bit value, compute its field inverse followed by the affine map, and construct the inverse substitution table. |
| `_xor`, `_shift_rows`, `_mix_columns` | XOR corresponding bytes, rotate rows using column-major indexing, and transform each column with field products. |
| `pkcs7_pad(data, block=16)` | Appends `n` copies of byte `n`, where `n` is the number of bytes to the next complete block. Aligned input gets an extra block. |
| `pkcs7_unpad(data, block=16)` | Validates alignment, length byte and all padding bytes before stripping. `_check_padding_size` enforces a block size from 1 to 255. |
| `cbc_encrypt(key, iv, plaintext)` | Expands the key once, pads the plaintext, and encrypts each block after XOR with the preceding ciphertext or IV. |
| `cbc_decrypt(key, iv, ciphertext)` | Reverses each block and XORs the result with the preceding ciphertext or IV, then checks and removes padding. |
| `ctr_crypt(key, nonce8, data, initial_counter=0)` | Encrypts an eight-byte nonce concatenated with an eight-byte big-endian counter. XORs each result with up to 16 data bytes. Running the same operation again recovers the data. |

AES operates on one 16-byte block. CBC and CTR determine how that primitive handles longer input. CBC pads; CTR can truncate its final keystream block. Reusing a CTR nonce with the same key repeats the keystream. [AES source](../cse242crypto/aes.py) · [Modes source](../cse242crypto/modes.py)

### SHA-256 and HMAC

```mermaid
flowchart LR
    Msg[Original bytes] --> Pad[Append marker, zeros and bit length]
    Pad --> Blocks[Split into 64-byte blocks]
    IV[Fixed initial state] --> Compress[Compress first block]
    Blocks --> Compress
    Compress --> More[Feed state through remaining blocks]
    More --> Digest[Pack eight words into a 32-byte digest]
```

| Function | What it computes |
| --- | --- |
| `sha256(data)` | Appends `0x80`, enough zeros, and the original 64-bit bit length. Updates the chain state once per 64-byte block and packs eight final 32-bit words. |
| `_rotate`, `_compress` | Wrap a 32-bit right rotation and perform one SHA-256 compression. Compression extends 16 input words to 64, runs 64 rounds, and adds the working words back into the incoming state. |
| `hmac_sha256(key, message)` | Hashes a long key, zero-pads it to 64 bytes, then hashes the message with the inner key mask and hashes that result with the outer key mask. |
| `compare_digest(a, b)` | Rejects unequal lengths and accumulates the XOR differences over equal-length inputs. Python execution does not guarantee constant timing. |

The 55-byte SHA-256 case leaves room for the marker and length in one block. A 56-byte message needs another block. A digest is unkeyed; HMAC adds a secret key so the receiver can authenticate the original bytes. [SHA-256 source](../cse242crypto/sha256.py) · [HMAC source](../cse242crypto/mac.py)

### RSA

| Function or record | What it computes |
| --- | --- |
| `PublicKey`, `PrivateKey` | Store the modulus and exponent; the private record also holds the factors, private exponent and precomputed CRT parameters. |
| `generate_keypair(bits=2048, e=65537)` | Uses `_prime_for_exponent` to find two distinct primes where `e` is invertible modulo each prime minus one. Computes the product, private exponent and CRT values. |
| `encrypt(m, public)` | Validates the integer via `_check_representative` and calculates `m^e mod n`. This is textbook RSA for integer demonstrations. |
| `decrypt(c, private)` | Computes one residue per prime and recombines using the stored inverse of `q modulo p`. |
| `sign(message, private)` and `sign_digest(digest32, private)` | Hash the message or accept a precomputed digest, respectively, then apply the private operation to the encoded digest and return the fixed-width signature bytes. |
| `verify(message, signature, public)` and `verify_digest(digest32, signature, public)` | Hash the message or accept a precomputed digest, respectively. Validate the signature width and range, apply the public operation and compare the entire expected encoding. |
| `_encoded_digest(digest, size)` | Creates the PKCS#1 v1.5 block with marker bytes, `ff` padding, the SHA-256 DigestInfo prefix and the digest. |
| `key_to_dict(key)`, `key_from_dict(fields)` | Serialize key integers as hex and parse them back. The parser checks field names, ranges and consistency of the CRT parameters. |

The file workflow calls `sign_digest` after hashing the file. Calling `sign` on the already computed digest would hash it a second time. [RSA source](../cse242crypto/rsa.py)

### File services and entry points

| Function or record | Responsibility |
| --- | --- |
| `keygen` | Reuses a complete valid key set, generates absent keys, or explicitly replaces keys when regeneration is requested. |
| `protect` | Reads the original, encrypts it with a fresh IV, calculates HMAC and SHA-256, signs the digest, writes the three artifacts and returns `Protection` metadata. |
| `verify` | Checks the selected original's tag and signature and compares it with the decrypted envelope. `Verification.ok` is true when all three checks succeed. |
| `decrypt` | Parses the envelope, recovers the plaintext, checks HMAC and signature and then writes the `.dec` file. A validation failure raises `VerificationError`. |
| `_write_outputs` | Stages data in temporary files and publishes them with no-clobber links by default or replacements when force is enabled. |
| `_read_symmetric`, `_read_public`, `_read_private` | Load and validate the relevant key records. The private-key loader checks that the public and private records agree. |
| `_sidecars`, `_plaintext`, `_tag` | Derive artifact names, parse and decrypt a versioned envelope, and parse a canonical HMAC tag. |
| `cli._parser`, `cli.main` | Define the commands, parse user input, dispatch into file services and select the process exit code. |
| `gui.main`, `FileApp.__init__` | Open the Tk window and create the input fields, operation buttons, status and results. |
| `FileApp._field`, `_browse_file`, `_browse_keys` | Construct file and key directory controls and open pickers. |
| `FileApp._start`, `_run`, `_show`, `_poll` | Validate selections, start background work, display output and receive progress/completion messages on the Tk thread. |

[File workflow source](../cse242crypto/filetool.py) · [CLI source](../cse242crypto/cli.py) · [GUI source](../cse242crypto/gui.py)

## 4. Prove that the outputs agree

A **known-answer vector** fixes the inputs and expected output ahead of time. A **reference-library comparison** feeds the same inputs to two implementations and checks their agreement. A **round trip** recovers input after applying an operation and its inverse. An **edge-case test** targets lengths, errors, or malformed data where mistakes are common. Together these are the course's V1–V4 checks.

| Source | What this repository checks |
| --- | --- |
| NIST FIPS 197 and AES CAVS | AES-128 encryption and decryption, key schedule words, the S-box, field examples, and a CAVS AES block case. See `aes.json`, `aes_internal.json` and `gf256.json`. |
| NIST SP 800-38A | ECB, CBC and CTR known answers. The CBC fixtures contain raw blocks, so the test compares the known ciphertext prefix and verifies the extra PKCS#7 block independently. CTR uses the published initial counter. See `aes.json` and `modes.json`. |
| NIST SHA-256 examples and RFC 6234 | Fixed digests for empty input, `abc`, the 448-bit message, the million-`a` example, and a CAVS short message. See `sha256.json`. |
| RFC 2104 and RFC 4231 | RFC 2104 specifies HMAC. RFC 4231 supplies test cases 1–4, 6 and 7, including long keys. See `mac.json`. |
| RFC 8017 and C2SP Wycheproof | RFC 8017 specifies the RSA encoding. The repository uses selected Wycheproof valid and invalid RSA SHA-256 signature cases. See `rsa.json`. |
| OWASP Cryptographic Storage Cheat Sheet | Design guidance for reviewing key handling, authenticated encryption and algorithm choices. It supplies security guidance rather than byte-for-byte test vectors. Use the NIST, RFC and Wycheproof data for executable checks. |

[NIST FIPS 197](https://doi.org/10.6028/NIST.FIPS.197) · [NIST SP 800-38A](https://doi.org/10.6028/NIST.SP.800-38A) · [NIST example values](https://csrc.nist.gov/projects/cryptographic-standards-and-guidelines/example-values) · [RFC 4231](https://www.rfc-editor.org/rfc/rfc4231) · [RFC 8017](https://www.rfc-editor.org/rfc/rfc8017) · [C2SP Wycheproof](https://github.com/C2SP/wycheproof) · [OWASP guidance](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html) · [Pinned fixture citations](CITATIONS.md)

### Commands and evidence

```bash
# Published examples only, including the slow SHA-256 vector
python -m pytest -k test_v1 -q

# Reproducible library comparisons, 1000 inputs per randomized loop by default
python -m pytest -k test_v2 -q

# Full suite
python -m pytest -q

# Fast suite used by CI
python -m pytest -m "not slow" -q

# Regenerate the detailed Markdown and CSV evidence from an actual run
python tools/make_test_report.py -q
```

The report generator writes `docs/TEST_RESULTS.md` and `docs/VECTOR_RESULTS.csv`. Read the vector name, source and result together. Use `tests/helpers.py` for the seed and `N_RANDOM` setting. The development libraries are available in tests and demo tools; the algorithm modules implement the calculations in Python. [Test results](TEST_RESULTS.md) · [Vector CSV](VECTOR_RESULTS.csv)

### Show two actual outputs side by side

```bash
python tools/compare_references.py
```

For example, the AES-128 case compares the project's ciphertext with PyCryptodome using key `000102030405060708090a0b0c0d0e0f` and block `00112233445566778899aabbccddeeff`. Both should print `69c4e0d86a7b0430d8cdb78070b4c55a`. The script also compares CBC with the same padding and IV, CTR with the same starting counter, SHA-256, HMAC and number theory. For RSA it generates one ephemeral demo key, uses that same key in both implementations, compares the complete deterministic signatures, and cross-verifies using `cryptography`. It prints `PASS` alongside exact values and exits with a nonzero status on a mismatch or failed verification. [Comparison script](../tools/compare_references.py)

## 5. Demo order and talking points

1. **Start with evidence.** Run `python -m pytest tests/test_aes.py -k test_v1 -q`. Show one NIST fixture, its expected hex and the test that consumes it.
2. **Show independent agreement.** Run `python tools/compare_references.py`. Explain why both AES inputs and mode parameters must agree. Point out the same full RSA signature on both sides.
3. **Protect and recover a file.** Run the CLI commands from section 2 or repeat the flow visually in the GUI. Explain the roles of the AES key, HMAC key, RSA signing key, and the IV. Verify that the recovered copy matches the original byte for byte.
4. **Prove tampering is detected.** Run `python tools/tamper_demo.py`. It creates disposable files and changes the original, ciphertext, tag and signature one at a time. An edited original fails the HMAC, signature and encrypted-copy checks. Editing a companion causes its relevant check to fail.
5. **Explain the limits.** Round trips can hide a shared implementation mistake, which is why we also check published vectors and independent libraries. This project uses educational Python primitives and a local file format. Production file protection needs vetted authenticated encryption and appropriate key management.
6. **Finish with measurements.** Open the report and explain the test inventory and CRT benchmark. Reproduce it with `python bench/benchmark.py` if you need measurements for a different machine.

[Eight-page report (PDF)](REPORT.pdf)
