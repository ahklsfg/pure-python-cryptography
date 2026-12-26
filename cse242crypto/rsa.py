"""Educational RSA primitives and RFC 8017 SHA-256 signatures."""

from typing import NamedTuple

from .mac import compare_digest
from .numtheory import egcd, gen_prime, modexp, modinv
from .sha256 import sha256

__all__ = [
    "PublicKey", "PrivateKey", "generate_keypair", "encrypt", "decrypt", "sign",
    "verify", "sign_digest", "verify_digest", "key_to_dict", "key_from_dict",
]

_SHA256_PREFIX = bytes.fromhex("3031300d060960864801650304020105000420")


class PublicKey(NamedTuple):
    n: int
    e: int


class PrivateKey(NamedTuple):
    n: int
    e: int
    d: int
    p: int
    q: int
    dp: int
    dq: int
    qinv: int


def _prime_for_exponent(bits, exponent):
    while True:
        prime = gen_prime(bits, top_two=True)
        if egcd(prime - 1, exponent)[0] == 1:
            return prime


def generate_keypair(bits=2048, e=65537):
    """Generate an exact-length RSA key; e must be odd and at least 3."""
    if bits < 512:
        raise ValueError("RSA modulus must be at least 512 bits")
    if e < 3 or e % 2 == 0 or e.bit_length() >= bits - 1:
        raise ValueError("RSA exponent must be odd, at least 3, and smaller than the modulus")
    p = _prime_for_exponent(bits // 2, e)
    q = _prime_for_exponent(bits - bits // 2, e)
    while p == q:
        q = _prime_for_exponent(bits - bits // 2, e)
    n = p * q
    order = (p - 1) * (q - 1) // egcd(p - 1, q - 1)[0]
    d = modinv(e, order)
    return PublicKey(n, e), PrivateKey(n, e, d, p, q, d % (p - 1), d % (q - 1), modinv(q, p))


def _check_representative(value, modulus):
    if not isinstance(value, int) or not 0 <= value < modulus:
        raise ValueError("RSA representative out of range")


def encrypt(m, public):
    """Apply the raw RSA public operation to an integer representative."""
    _check_representative(m, public.n)
    return modexp(m, public.e, public.n)


def decrypt(c, private):
    """Apply the raw RSA private operation with CRT recombination."""
    _check_representative(c, private.n)
    first = modexp(c % private.p, private.dp, private.p)
    second = modexp(c % private.q, private.dq, private.q)
    correction = private.qinv * (first - second) % private.p
    return second + correction * private.q


def _encoded_digest(digest, size):
    if len(digest) != 32:
        raise ValueError("SHA-256 digest must be 32 bytes")
    digest_info = _SHA256_PREFIX + bytes(digest)
    padding = size - len(digest_info) - 3
    if padding < 8:
        raise ValueError("RSA modulus is too small for this signature encoding")
    return b"\x00\x01" + b"\xff" * padding + b"\x00" + digest_info


def sign_digest(digest32, private):
    """Sign a precomputed SHA-256 digest."""
    size = (private.n.bit_length() + 7) // 8
    encoded = _encoded_digest(digest32, size)
    return decrypt(int.from_bytes(encoded, "big"), private).to_bytes(size, "big")


def verify_digest(digest32, signature, public):
    """Validate a signature against the complete expected encoded digest."""
    size = (public.n.bit_length() + 7) // 8
    if len(signature) != size or len(digest32) != 32:
        return False
    representative = int.from_bytes(signature, "big")
    if representative >= public.n:
        return False
    try:
        expected = _encoded_digest(digest32, size)
    except ValueError:
        return False
    actual = encrypt(representative, public).to_bytes(size, "big")
    return compare_digest(expected, actual)


def sign(message, private):
    """Sign the SHA-256 digest of a message."""
    return sign_digest(sha256(message), private)


def verify(message, signature, public):
    """Verify a SHA-256 RSA signature."""
    return verify_digest(sha256(message), signature, public)


def key_to_dict(key):
    """Serialize a key using hexadecimal integer fields."""
    return {name: format(value, "x") for name, value in zip(key._fields, key)}


def key_from_dict(fields):
    """Load and check a public or private key serialized as hexadecimal fields."""
    if not isinstance(fields, dict):
        raise ValueError("invalid RSA key data")
    if fields.keys() == set(PublicKey._fields):
        key_type = PublicKey
    elif fields.keys() == set(PrivateKey._fields):
        key_type = PrivateKey
    else:
        raise ValueError("invalid RSA key fields")
    try:
        key = key_type(*(int(fields[name], 16) for name in key_type._fields))
    except (ValueError, TypeError) as error:
        raise ValueError("invalid RSA key number") from error
    if key.n.bit_length() < 512 or key.e < 3 or key.e >= key.n or key.e % 2 == 0:
        raise ValueError("invalid RSA public parameters")
    if isinstance(key, PrivateKey):
        n, e, d, p, q, dp, dq, qinv = key
        if min(p, q) <= 2 or p == q or p * q != n:
            raise ValueError("invalid RSA private factors")
        if (d <= 0 or e * d % (p - 1) != 1 or e * d % (q - 1) != 1
                or dp != d % (p - 1) or dq != d % (q - 1) or q * qinv % p != 1):
            raise ValueError("invalid RSA private parameters")
    return key
