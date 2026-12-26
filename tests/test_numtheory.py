"""Reference comparisons and behavioral checks for the number-theory API."""

from math import gcd, isqrt, prod
from random import Random

from Crypto.Util.number import isPrime
import pytest

from cse242crypto import numtheory
from helpers import N_RANDOM, SEED, load_vectors


@pytest.mark.parametrize("vector", load_vectors("numtheory"), ids=lambda item: item["name"])
def test_v1_classic_examples(vector):
    name = vector["name"]
    inputs = {key: int(value, 16) for key, value in vector["inputs"].items()}
    expected, = (int(value, 16) for value in vector["expected"].values())
    if name == "crt":
        result = numtheory.crt(
            [inputs[f"residue_{index}"] for index in range(1, 4)],
            [inputs[f"modulus_{index}"] for index in range(1, 4)],
        )
    else:
        result = getattr(numtheory, name)(**inputs)
        if name == "egcd":
            result, x, y = result
            assert inputs["a"] * x + inputs["b"] * y == result
    assert result == expected, vector["source"]


def test_v2_egcd_and_inverse():
    rng = Random(SEED)
    for case in range(N_RANDOM):
        a = rng.randrange(-(1 << 256), 1 << 256)
        modulus = rng.randrange(2, 1 << 256)
        context = f"{SEED=}, {case=}"
        result, x, y = numtheory.egcd(a, modulus)
        assert result == gcd(a, modulus) == a * x + modulus * y, context
        if result == 1:
            inverse = numtheory.modinv(a, modulus)
            assert inverse == pow(a, -1, modulus), context
            assert a * inverse % modulus == 1, context
        else:
            with pytest.raises(ValueError):
                pow(a, -1, modulus)
            with pytest.raises(ValueError):
                numtheory.modinv(a, modulus)


def test_v2_modexp():
    rng = Random(SEED)
    for case in range(N_RANDOM):
        base = rng.getrandbits(2048)
        exponent = rng.getrandbits(2048)
        modulus = rng.getrandbits(2048) | 1
        assert numtheory.modexp(base, exponent, modulus) == pow(
            base, exponent, modulus
        ), f"{SEED=}, {case=}"


def test_v2_primality():
    rng = Random(SEED)
    for case in range(N_RANDOM):
        candidate = rng.getrandbits(512)
        assert numtheory.is_probable_prime(candidate) == isPrime(
            candidate, false_positive_prob=2 ** -80, randfunc=rng.randbytes
        ), f"{SEED=}, {case=}"


def test_v2_primality_against_trial_division():
    for candidate in range(20_000):
        expected = candidate >= 2 and all(
            candidate % divisor != 0 for divisor in range(2, isqrt(candidate) + 1)
        )
        assert numtheory.is_probable_prime(candidate) == expected, candidate


def test_v3_crt_round_trips():
    rng = Random(SEED)
    for case in range(N_RANDOM):
        moduli = rng.sample((3, 5, 7, 11, 13, 17, 19, 23), k=4)
        value = rng.randrange(prod(moduli))
        residues = [value % modulus for modulus in moduli]
        assert numtheory.crt(residues, moduli) == value, f"{SEED=}, {case=}"


def test_v3_generated_primes():
    rng = Random(SEED)
    for _ in range(100):
        prime = numtheory.gen_prime(128)
        assert prime.bit_length() == 128
        assert isPrime(prime, false_positive_prob=2 ** -80, randfunc=rng.randbytes)


@pytest.mark.parametrize("bits", [2, 8, 16, 64, 256, 1024])
def test_v3_generated_prime_sizes(bits):
    prime = numtheory.gen_prime(bits, top_two=True)
    assert prime.bit_length() == bits
    assert prime >> (bits - 2) == 3
    assert isPrime(prime, false_positive_prob=2 ** -80)


@pytest.mark.slow
def test_v3_generate_2048_bit_prime():
    prime = numtheory.gen_prime(2048)
    assert prime.bit_length() == 2048
    assert isPrime(prime, false_positive_prob=2 ** -80)


@pytest.mark.parametrize("a,b", [(0, 0), (0, -9), (-7, 0), (-240, -46), (240, -46)])
def test_v4_signed_egcd(a, b):
    result, x, y = numtheory.egcd(a, b)
    assert result == gcd(a, b) == a * x + b * y


@pytest.mark.parametrize("a,modulus", [(2, 4), (3, 1), (3, 0), (3, -7)])
def test_v4_invalid_inverse(a, modulus):
    with pytest.raises(ValueError):
        numtheory.modinv(a, modulus)


def test_v4_modexp_edges():
    assert numtheory.modexp(2, 0, 7) == 1
    assert numtheory.modexp(2, 0, 1) == 0
    assert numtheory.modexp(-3, -1, 11) == 7
    assert numtheory.modexp(3, 96, 97) == 1
    with pytest.raises(ValueError):
        numtheory.modexp(2, -1, 4)
    with pytest.raises(ValueError):
        numtheory.modexp(2, 3, 0)


@pytest.mark.parametrize("value", [0, 1, -7, 561, 1105, 1729, 2465, 2821, 6601,
                                   8911, 2047, 3277, 4033, 4681, 8321])
def test_v4_composites_and_nonprimes(value):
    assert not numtheory.is_probable_prime(value)


@pytest.mark.parametrize("value", [2, 3, 97, 2**61 - 1, 2**127 - 1, 2**521 - 1])
def test_v4_known_primes(value):
    assert numtheory.is_probable_prime(value)


def test_v4_miller_rabin_rounds(monkeypatch):
    # 1,373,653 passes a base-2 round and fails a base-5 round.
    draws = iter([0, 3])
    monkeypatch.setattr(numtheory, "randbelow", lambda _: next(draws))
    assert not numtheory.is_probable_prime(1_373_653, rounds=2)
    with pytest.raises(ValueError):
        numtheory.is_probable_prime(97, rounds=0)


def test_v4_prime_generation_retries_with_fresh_bits(monkeypatch):
    draws = iter([0, 2, 4])
    monkeypatch.setattr(numtheory, "randbits", lambda _: next(draws))
    assert numtheory.gen_prime(4) == 11  # Discards 9 before accepting 11.
    assert numtheory.gen_prime(4) == 13
    with pytest.raises(ValueError):
        numtheory.gen_prime(1)


@pytest.mark.parametrize("residues,moduli", [([], []), ([1], []), ([1], [0]),
                                            ([1, 3], [4, 6])])
def test_v4_invalid_crt(residues, moduli):
    with pytest.raises(ValueError):
        numtheory.crt(residues, moduli)


def test_v4_crt_signed_residue_and_unit_modulus():
    assert numtheory.crt([-1, 25], [5, 1]) == 4
