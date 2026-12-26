# Pure-Python Cryptography

> AES-128, SHA-256, HMAC and 2048-bit RSA built from integers and bytes — no crypto libraries — with a file-protection CLI and desktop app, validated against published NIST/RFC vectors.

![CI](https://github.com/ahklsfg/pure-python-cryptography/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/tests-167%20passing-brightgreen)
![License](https://img.shields.io/badge/License-MIT-yellow)

`cse242crypto` implements the core of modern symmetric and asymmetric cryptography **from scratch** in pure Python — the AES S-box is computed from GF(2⁸) arithmetic, primes come from Miller–Rabin over the standard library's `secrets`, and RSA signatures use EMSA-PKCS1-v1_5. No `hashlib`, no `cryptography`, no `pycryptodome` in the library itself; a compliance test enforces that. Reference libraries appear **only in the tests**, to prove the implementation agrees with them.

On top of the primitives sits a real deliverable: a command-line tool and a Tk desktop app that encrypt a file (AES-128-CBC), authenticate it (HMAC-SHA256) and sign its digest (RSA), then verify and recover it — with tamper detection on every part.

> **Team project**, built for a cryptography course. This is a sanitised, self-contained copy.

## What it implements

| Area | Module | Contents |
|---|---|---|
| Number theory | `numtheory.py` | Extended Euclid, modular inverse, square-and-multiply, Miller–Rabin, prime generation, CRT |
| AES | `gf256.py`, `aes.py` | GF(2⁸) arithmetic, computed S-box, AES-128 key expansion, block encrypt/decrypt |
| Modes | `modes.py` | AES-CBC with PKCS#7 padding, AES-CTR |
| Hash & MAC | `sha256.py`, `mac.py` | SHA-256, HMAC-SHA256 |
| Public key | `rsa.py` | 2048-bit key generation, integer encryption, CRT decryption, PKCS#1 v1.5 signatures |
| File tool | `cli.py`, `gui.py` | Protect / verify / decrypt a file, shared by the CLI and the desktop app |

## Why it's trustworthy

Correctness is argued three independent ways, so a single mistake can't pass unnoticed:

- **Published test vectors** — NIST FIPS 197 (AES), SP 800-38A (modes), CAVS (SHA-256), RFC 4231 (HMAC) and C2SP Wycheproof (RSA), each stored in `tests/vectors/` with its source.
- **Independent agreement** — 1,000+ randomized inputs cross-checked against PyCryptodome, `hashlib` and `hmac`.
- **Round trips and boundaries** — encrypt→decrypt and sign→verify for message lengths 0–1000 bytes, plus SHA-256 padding edges and invalid PKCS#7 padding.

```
167 passed · 0 failed · Python 3.10 and 3.12 (Linux) + a Windows CLI job on every push
```

See [docs/TEST_RESULTS.md](docs/TEST_RESULTS.md) and [docs/CITATIONS.md](docs/CITATIONS.md) for the full inventory and provenance, and the [eight-page report](docs/REPORT.pdf) for the design write-up.

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: py -m venv .venv; .venv\Scripts\Activate.ps1
python -m pip install -e .
python -m pip install -r requirements-dev.txt          # test/reference libraries only
python -m pytest -m "not slow"                          # same checks as CI
```

Protect and recover a file:

```bash
printf 'secret notes\n' > sample.txt
python -m cse242crypto.cli --keys keys/demo protect sample.txt   # -> .enc, .hmac, .sig
python -m cse242crypto.cli --keys keys/demo verify  sample.txt
python -m cse242crypto.cli --keys keys/demo decrypt sample.txt.enc
```

The desktop app is `python -m cse242crypto.gui`. The file format and exit codes are documented in [docs/CLI.md](docs/CLI.md); the full trace from a file to the primitives is in [docs/WALKTHROUGH.md](docs/WALKTHROUGH.md).

## Performance

Pure Python is the point, so it is slower than C-backed libraries — by a known, measured margin. `python bench/benchmark.py` reproduces [docs/benchmarks.csv](docs/benchmarks.csv); on a reference run AES-CBC on 32 KiB runs at ~0.09 MiB/s against PyCryptodome's ~600 MiB/s, and a 1024-bit prime takes about 1 s.

## Scope

Educational. It uses in-memory operations and a local file format with plaintext authentication, and is **not** meant for production or remote use, which need vetted authenticated encryption and real key management.

## License

[MIT](LICENSE).
