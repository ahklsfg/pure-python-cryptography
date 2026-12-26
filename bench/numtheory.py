"""Measure random prime generation using python -m bench.numtheory."""

from statistics import mean
from time import perf_counter

from cse242crypto.numtheory import gen_prime


def main():
    samples = 3
    for bits in (512, 1024):
        durations = []
        for _ in range(samples):
            start = perf_counter()
            gen_prime(bits)
            durations.append(perf_counter() - start)
        print(f"{bits}-bit primes: {mean(durations):.3f} s mean ({samples} samples)")


if __name__ == "__main__":
    main()
