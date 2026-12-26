"""AES-128 known answers, reference comparisons, and edge cases."""

from random import Random

from Crypto.Cipher import AES
import pytest

from cse242crypto import aes
from helpers import N_RANDOM, SEED, load_vectors, unhex


@pytest.mark.parametrize("vector", load_vectors("aes"), ids=lambda vector: vector["name"])
def test_v1_block_cipher(vector):
    key = unhex(vector["inputs"]["key16"])
    block = unhex(vector["inputs"]["block16"])
    ciphertext = unhex(vector["expected"]["ciphertext"])
    assert aes.encrypt_block(block, key) == ciphertext, vector["source"]
    assert aes.decrypt_block(ciphertext, key) == block, vector["source"]


_INTERNAL = {vector["name"]: vector for vector in load_vectors("aes_internal")}


def test_v1_key_schedule():
    vector = _INTERNAL["key-schedule"]
    keys = aes.expand_key(unhex(vector["inputs"]["key16"]))
    assert len(keys) == 11
    assert all(isinstance(key, bytes) and len(key) == 16 for key in keys)
    assert b"".join(keys) == unhex(vector["expected"]["round_keys"])


def test_v1_sbox():
    vector = _INTERNAL["sbox"]
    values = unhex(vector["inputs"]["inputs"])
    assert bytes(aes.SBOX[value] for value in values) == unhex(
        vector["expected"]["substitutions"]
    )
    assert len(set(aes.SBOX)) == 256
    assert all(aes.SBOX[value] != value for value in values)
    assert all(aes.INV_SBOX[aes.SBOX[value]] == value for value in values)


def test_v1_initial_add_round_key():
    vector = _INTERNAL["initial-add-round-key"]
    block = unhex(vector["inputs"]["block16"])
    key = unhex(vector["inputs"]["key16"])
    assert aes._xor(block, aes.expand_key(key)[0]) == unhex(vector["expected"]["state"])


def test_v2_reference_cipher():
    rng = Random(SEED)
    for case in range(N_RANDOM):
        key, block = rng.randbytes(16), rng.randbytes(16)
        reference = AES.new(key, AES.MODE_ECB)
        assert aes.encrypt_block(block, key) == reference.encrypt(block), f"{SEED=}, {case=}"
        assert aes.decrypt_block(block, key) == reference.decrypt(block), f"{SEED=}, {case=}"


def test_v3_round_trips():
    rng = Random(SEED)
    for case in range(N_RANDOM):
        key, block = rng.randbytes(16), rng.randbytes(16)
        assert aes.decrypt_block(aes.encrypt_block(block, key), key) == block, f"{SEED=}, {case=}"


@pytest.mark.parametrize("size", [0, 15, 17])
def test_v4_invalid_lengths(size):
    block = bytes(16)
    with pytest.raises(ValueError, match="keys"):
        aes.expand_key(bytes(size))
    for operation in (aes.encrypt_block, aes.decrypt_block):
        with pytest.raises(ValueError, match="blocks"):
            operation(bytes(size), block)
        with pytest.raises(ValueError, match="keys"):
            operation(block, bytes(size))


@pytest.mark.parametrize("key_byte", [0, 255])
@pytest.mark.parametrize("block_byte", [0, 255])
def test_v4_uniform_bytes(key_byte, block_byte):
    key = bytes([key_byte]) * 16
    block = bytes([block_byte]) * 16
    expected = AES.new(key, AES.MODE_ECB).encrypt(block)
    assert aes.encrypt_block(block, key) == expected
    assert aes.decrypt_block(expected, key) == block


def test_v4_one_bit_changes():
    key = bytes(range(16))
    baseline = int.from_bytes(aes.encrypt_block(bytes(16), key), "big")
    changed_bits = []
    for bit in range(128):
        block = (1 << bit).to_bytes(16, "big")
        changed = int.from_bytes(aes.encrypt_block(block, key), "big")
        changed_bits.append((baseline ^ changed).bit_count())
    assert 55 <= sum(changed_bits) / len(changed_bits) <= 73
