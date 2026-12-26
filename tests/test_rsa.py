"""Wycheproof verification and cross-implementation RSA checks."""

from math import lcm
from random import Random

from Crypto.Hash import SHA256
from Crypto.PublicKey import RSA
from Crypto.Signature import pkcs1_15
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa as reference_rsa
import pytest

from cse242crypto import rsa
from cse242crypto.numtheory import modexp
from helpers import N_RANDOM, SEED, load_vectors


@pytest.fixture(scope="module")
def keypair():
    return rsa.generate_keypair(512)


@pytest.mark.parametrize("vector", load_vectors("rsa"), ids=lambda entry: entry["name"])
def test_v1_wycheproof(vector):
    args = vector["inputs"]
    public = rsa.PublicKey(int(args["n"], 16), int(args["e"], 16))
    assert rsa.verify(bytes.fromhex(args["message"]), bytes.fromhex(args["signature"]), public) == (
        vector["expected"]["valid"] == "01"
    )


def _cross_check_signatures(keys, count):
    public, private = keys
    reference = RSA.construct((private.n, private.e, private.d, private.p, private.q))
    verifier = reference_rsa.RSAPublicNumbers(public.e, public.n).public_key()
    rng = Random(SEED)
    for case in range(count):
        message = rng.randbytes(case % 1001)
        signature = rsa.sign(message, private)
        digest = SHA256.new(message)
        assert signature == pkcs1_15.new(reference).sign(digest), (SEED, case)
        pkcs1_15.new(reference.public_key()).verify(digest, signature)
        verifier.verify(signature, message, padding.PKCS1v15(), hashes.SHA256())
        assert rsa.verify(message, signature, public), (SEED, case)


def test_v2_signatures(keypair):
    _cross_check_signatures(keypair, N_RANDOM)


def _round_trips(keypair, count):
    public, private = keypair
    rng = Random(SEED)
    for value in (0, 1, public.n - 1):
        assert rsa.decrypt(rsa.encrypt(value, public), private) == value
    for case in range(count):
        value = rng.randrange(public.n)
        encrypted = rsa.encrypt(value, public)
        assert rsa.decrypt(encrypted, private) == value, (SEED, case)
        ciphertext = rng.randrange(public.n)
        assert rsa.decrypt(ciphertext, private) == modexp(ciphertext, private.d, public.n), (SEED, case)


def test_v3_encryption_round_trips(keypair):
    _round_trips(keypair, N_RANDOM)


@pytest.mark.slow
def test_v3_full_size_key():
    public, private = rsa.generate_keypair()
    assert public.n.bit_length() == 2048 and private.p * private.q == public.n
    assert private.e * private.d % lcm(private.p - 1, private.q - 1) == 1
    _round_trips((public, private), 20)
    _cross_check_signatures((public, private), 20)


def test_v4_signature_edges(keypair):
    public, private = keypair
    signature = rsa.sign(b"", private)
    assert rsa.verify(b"", signature, public)
    assert not rsa.verify(b"x", signature, public)
    assert not rsa.verify(b"", signature[1:], public)
    assert not rsa.verify(b"", public.n.to_bytes(64, "big"), public)
    assert not rsa.verify(b"", bytes([signature[0] ^ 1]) + signature[1:], public)
    wrong, _ = rsa.generate_keypair(512, e=3)
    assert wrong.e == 3
    assert not rsa.verify(b"", signature, wrong)
    with pytest.raises(ValueError):
        rsa.sign_digest(bytes(31), private)


def test_v4_key_validation(keypair):
    public, private = keypair
    for key in (public, private):
        assert rsa.key_from_dict(rsa.key_to_dict(key)) == key
    values = rsa.key_to_dict(private)
    values["qinv"] = "0"
    with pytest.raises(ValueError):
        rsa.key_from_dict(values)
    for value in (-1, public.n):
        with pytest.raises(ValueError):
            rsa.encrypt(value, public)
        with pytest.raises(ValueError):
            rsa.decrypt(value, private)
    with pytest.raises(ValueError):
        rsa.generate_keypair(511)
    with pytest.raises(ValueError):
        rsa.generate_keypair(512, e=2)
