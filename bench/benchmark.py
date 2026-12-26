"""Benchmark the educational implementation and installed reference libraries."""

import csv
import hashlib
import hmac
from pathlib import Path
import platform
import statistics
from time import perf_counter

from Crypto.Cipher import AES
from Crypto.Hash import SHA256
from Crypto.PublicKey import RSA
from Crypto.Signature import pkcs1_15
from Crypto.Util.Padding import pad
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from cse242crypto import aes, mac, modes, numtheory, rsa
from cse242crypto.sha256 import sha256

DOCS = Path(__file__).resolve().parents[1] / "docs"
SAMPLES = 5


def measure(operation, repeats):
    operation()
    timings = []
    for _ in range(SAMPLES):
        start = perf_counter()
        for _ in range(repeats):
            operation()
        timings.append((perf_counter() - start) / repeats)
    return statistics.median(timings)


def main():
    cpu = platform.processor() or platform.machine()
    cpuinfo = Path("/proc/cpuinfo")
    if cpuinfo.exists():
        cpu = next((line.split(":", 1)[1].strip() for line in cpuinfo.read_text().splitlines()
                    if line.startswith("model name")), cpu)
    environment = f"{platform.platform()} | {cpu} | Python {platform.python_version()}"
    print(environment, flush=True)
    (DOCS / "BENCHMARK_ENV.txt").write_text(environment + "\n", encoding="utf-8")
    key, iv, nonce = bytes(16), bytes(16), bytes(8)
    block, payload = bytes(16), b"benchmark data!!" * 2048
    public, private = rsa.generate_keypair()
    reference_key = RSA.construct((private.n, private.e, private.d, private.p, private.q))
    reference_signature = pkcs1_15.new(reference_key)
    reference_digest = SHA256.new(block)
    ciphertext = rsa.encrypt(123456789, public)
    signature = rsa.sign(block, private)
    primitive = AES.new(key, AES.MODE_ECB)

    cases = [
        ("symmetric", "AES block", len(block), 100, lambda: aes.encrypt_block(block, key),
         lambda: primitive.encrypt(block), "PyCryptodome (reuses key schedule)"),
        ("symmetric", "AES-CBC", len(payload), 1, lambda: modes.cbc_encrypt(key, iv, payload),
         lambda: AES.new(key, AES.MODE_CBC, iv).encrypt(pad(payload, 16)), "PyCryptodome"),
        ("symmetric", "AES-CTR", len(payload), 1, lambda: modes.ctr_crypt(key, nonce, payload),
         lambda: AES.new(key, AES.MODE_CTR, nonce=nonce).encrypt(payload), "PyCryptodome"),
        ("symmetric", "SHA-256", len(payload), 1, lambda: sha256(payload),
         lambda: hashlib.sha256(payload).digest(), "hashlib"),
        ("symmetric", "HMAC-SHA256", len(payload), 1, lambda: mac.hmac_sha256(key, payload),
         lambda: hmac.digest(key, payload, "sha256"), "hmac"),
        ("asymmetric", "Modexp 2048-bit", 0, 5,
         lambda: numtheory.modexp(private.q, private.d, public.n),
         lambda: pow(private.q, private.d, public.n), "built-in pow"),
        ("asymmetric", "RSA decrypt", 0, 5, lambda: rsa.decrypt(ciphertext, private),
         lambda: numtheory.modexp(ciphertext, private.d, public.n), "our modexp without CRT"),
        ("asymmetric", "RSA sign", 0, 5, lambda: rsa.sign(block, private),
         lambda: reference_signature.sign(SHA256.new(block)), "PyCryptodome"),
        ("asymmetric", "RSA verify", 0, 50, lambda: rsa.verify(block, signature, public),
         lambda: reference_signature.verify(reference_digest, signature), "PyCryptodome"),
        ("asymmetric", "RSA keygen", 0, 1, rsa.generate_keypair,
         lambda: RSA.generate(2048), "PyCryptodome"),
    ]
    rows = []
    for group, name, size, repeats, ours, reference, reference_name in cases:
        own_seconds, other_seconds = measure(ours, repeats), measure(reference, repeats)
        rows.append(dict(group=group, operation=name, payload_bytes=size, samples=SAMPLES,
                         own_seconds=own_seconds, reference_seconds=other_seconds,
                         reference=reference_name, own_mib_s=size / own_seconds / 1048576 if size else "",
                         reference_mib_s=size / other_seconds / 1048576 if size else "",
                         prime_mean_seconds=""))
        print(f"{name:18} {own_seconds:.6g} s vs {other_seconds:.6g} s", flush=True)
    for bits in (512, 1024):
        durations = []
        for _ in range(SAMPLES):
            start = perf_counter()
            numtheory.gen_prime(bits)
            durations.append(perf_counter() - start)
        rows.append(dict(group="prime", operation=f"{bits}-bit prime", payload_bytes=0, samples=SAMPLES,
                         own_seconds=statistics.median(durations),
                         prime_mean_seconds=statistics.mean(durations)))
        print(f"{bits}-bit prime mean {statistics.mean(durations):.3f} s", flush=True)
    with (DOCS / "benchmarks.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    figures = DOCS / "figures"
    figures.mkdir(exist_ok=True)
    for group in ("symmetric", "asymmetric"):
        selected = [row for row in rows if row["group"] == group]
        figure, axes = plt.subplots(figsize=(8.4, 3.2), layout="constrained")
        positions = list(range(len(selected)))
        axes.bar([i - 0.19 for i in positions], [row["own_seconds"] * 1000 for row in selected],
                 0.38, label="Course implementation", color="#265b53")
        axes.bar([i + 0.19 for i in positions], [row["reference_seconds"] * 1000 for row in selected],
                 0.38, label="Reference (see CSV)", color="#8e5532")
        axes.set_xticks(positions, [row["operation"] for row in selected])
        axes.set_yscale("log")
        axes.set_ylabel("Median milliseconds per operation")
        axes.grid(axis="y", alpha=0.2)
        axes.legend(loc="upper center", bbox_to_anchor=(0.5, 1.17), ncols=2, frameon=False)
        figure.savefig(figures / f"{group}.png", dpi=180)
        plt.close(figure)


if __name__ == "__main__":
    main()
