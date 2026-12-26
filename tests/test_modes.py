"""SP 800-38A modes, padding, independent comparisons and round trips."""

from random import Random

from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
import pytest

from cse242crypto import modes
from helpers import N_RANDOM, SEED, load_vectors


@pytest.mark.parametrize("vector", load_vectors("modes"), ids=lambda entry: entry["name"])
def test_v1_modes(vector):
    args = {name: bytes.fromhex(value) for name, value in vector["inputs"].items()}
    expected = bytes.fromhex(vector["expected"]["ciphertext"])
    if "iv" in args:
        ciphertext = modes.cbc_encrypt(**args)
        assert ciphertext[:-16] == expected
        reference = AES.new(args["key"], AES.MODE_CBC, ciphertext[:-16][-16:])
        last_block = reference.encrypt(bytes([16]) * 16)
        assert modes.cbc_decrypt(args["key"], args["iv"], expected + last_block) == args["plaintext"]
    else:
        args["initial_counter"] = int.from_bytes(args["initial_counter"], "big")
        assert modes.ctr_crypt(**args) == expected
        args["data"] = expected
        assert modes.ctr_crypt(**args) == bytes.fromhex(vector["inputs"]["data"])


def test_v2_modes_reference():
    rng = Random(SEED)
    for case in range(N_RANDOM):
        key, iv, nonce = rng.randbytes(16), rng.randbytes(16), rng.randbytes(8)
        data = rng.randbytes(rng.randrange(1001))
        cbc = AES.new(key, AES.MODE_CBC, iv).encrypt(pad(data, 16))
        ctr = AES.new(key, AES.MODE_CTR, nonce=nonce).encrypt(data)
        assert modes.cbc_encrypt(key, iv, data) == cbc, (SEED, case)
        assert modes.cbc_decrypt(key, iv, cbc) == data, (SEED, case)
        assert modes.ctr_crypt(key, nonce, data) == ctr, (SEED, case)


def test_v3_round_trips():
    rng = Random(SEED)
    key, iv, nonce = bytes(16), bytes(16), bytes(8)
    for length in range(1001):
        data = rng.randbytes(length)
        assert modes.pkcs7_unpad(modes.pkcs7_pad(data)) == data
        assert modes.cbc_decrypt(key, iv, modes.cbc_encrypt(key, iv, data)) == data
        assert modes.ctr_crypt(key, nonce, modes.ctr_crypt(key, nonce, data)) == data


@pytest.mark.parametrize("data", [b"", bytes(15), bytes(16), b"x" * 15 + b"\x11",
                                  b"\x01" * 14 + b"\x02\x03"])
def test_v4_invalid_padding(data):
    with pytest.raises(ValueError, match="invalid PKCS#7 padding"):
        modes.pkcs7_unpad(data)


def test_v4_counter_wrap_and_lengths():
    key, nonce = bytes(16), bytes(8)
    reference = AES.new(key, AES.MODE_ECB)
    start = (1 << 64) - 1
    expected = reference.encrypt(nonce + start.to_bytes(8, "big")) + reference.encrypt(bytes(16))
    assert modes.ctr_crypt(key, nonce, bytes(32), initial_counter=start) == expected
    for size in range(101):
        assert len(modes.ctr_crypt(key, nonce, bytes(size))) == size


def test_v4_cbc_validation():
    key, iv = bytes(16), bytes(16)
    for data in (b"", bytes(16), bytes(32)):
        assert len(modes.cbc_encrypt(key, iv, data)) == len(data) + 16
    broken = AES.new(key, AES.MODE_CBC, iv).encrypt(bytes(16))
    with pytest.raises(ValueError, match="padding"):
        modes.cbc_decrypt(key, iv, broken)
    with pytest.raises(ValueError):
        modes.cbc_decrypt(key, iv, bytes(17))
    with pytest.raises(ValueError):
        modes.cbc_encrypt(key, b"", b"")
    with pytest.raises(ValueError):
        modes.ctr_crypt(key, b"", b"")
    with pytest.raises(ValueError):
        modes.pkcs7_pad(b"", 256)
