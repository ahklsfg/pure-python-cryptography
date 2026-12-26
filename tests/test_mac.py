"""RFC HMAC-SHA256 vectors and reference comparisons."""

import hmac
from random import Random

import pytest

from cse242crypto.mac import compare_digest, hmac_sha256
from helpers import N_RANDOM, SEED, load_vectors


@pytest.mark.parametrize("vector", load_vectors("mac"), ids=lambda entry: entry["name"])
def test_v1_rfc4231(vector):
    inputs = {key: bytes.fromhex(value) for key, value in vector["inputs"].items()}
    assert hmac_sha256(**inputs).hex() == vector["expected"]["digest"]


def test_v2_hmac_reference():
    rng = Random(SEED)
    for case in range(N_RANDOM):
        key, data = rng.randbytes(rng.randrange(201)), rng.randbytes(rng.randrange(1001))
        assert hmac_sha256(key, data) == hmac.digest(key, data, "sha256"), (SEED, case)


def test_v3_tag_comparison():
    tag = hmac_sha256(b"key", b"message")
    assert compare_digest(tag, tag)
    assert not compare_digest(tag, bytes([tag[0] ^ 1]) + tag[1:])
    assert not compare_digest(tag, tag[:-1])


@pytest.mark.parametrize("size", [0, 63, 64, 65, 131])
def test_v4_empty_message(size):
    key = bytes(range(size))
    assert hmac_sha256(key, b"") == hmac.digest(key, b"", "sha256")
