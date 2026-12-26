"""HMAC-SHA256 as defined by RFC 2104."""

from .sha256 import sha256

__all__ = ["hmac_sha256", "compare_digest"]


def hmac_sha256(key, message):
    """Return the 32-byte HMAC-SHA256 authentication tag."""
    if len(key) > 64:
        key = sha256(key)
    key = bytes(key).ljust(64, b"\x00")
    inner = bytes(value ^ 0x36 for value in key)
    outer = bytes(value ^ 0x5C for value in key)
    return sha256(outer + sha256(inner + bytes(message)))


def compare_digest(a, b):
    """Compare byte strings without returning early on differing bytes."""
    if len(a) != len(b):
        return False
    difference = 0
    for left, right in zip(a, b):
        difference |= left ^ right
    return difference == 0
