"""FIPS SHA-256 tests against published examples and hashlib."""

import hashlib
from random import Random

import pytest

from cse242crypto.sha256 import sha256
from helpers import N_RANDOM, SEED, load_vectors

_VECTORS = [
    pytest.param(vector, id=vector["name"],
                 marks=pytest.mark.slow if "repeat" in vector["inputs"] else ())
    for vector in load_vectors("sha256")
]


@pytest.mark.parametrize("vector", _VECTORS)
def test_v1_digest(vector):
    inputs = vector["inputs"]
    message = bytes.fromhex(inputs["data"]) * int(inputs.get("repeat", "01"), 16)
    assert sha256(message).hex() == vector["expected"]["digest"]


def test_v2_sha256_reference():
    rng = Random(SEED)
    for case in range(N_RANDOM):
        data = rng.randbytes(rng.randrange(2001))
        assert sha256(data) == hashlib.sha256(data).digest(), (SEED, case)


def test_v3_consistent_bytes_like_inputs():
    data = b"sha-256"
    assert sha256(data) == sha256(bytearray(data)) == sha256(memoryview(data))


@pytest.mark.parametrize("size", [0, 1, 55, 56, 57, 63, 64, 65, 119, 120, 128])
def test_v4_padding_boundaries(size):
    data = bytes(range(size))
    assert sha256(data) == hashlib.sha256(data).digest()


def test_v4_invalid_input():
    with pytest.raises(TypeError):
        sha256("abc")
