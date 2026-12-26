"""Arithmetic in the AES finite field."""

__all__ = [
    "gf_mul",
    "gf_inv",
    "xtime",
]


def _validate_byte(value):
    if not isinstance(value, int) or not 0 <= value <= 0xFF:
        raise ValueError("AES field elements must be integers from 0 to 255")


def _xtime(a):
    # Drop x^8 and add the remaining terms of the AES modulus if needed.
    doubled = (a << 1) & 0xFF
    if a & 0x80:
        doubled ^= 0x1B
    return doubled


def xtime(a):
    """Multiply an AES field element by x."""
    _validate_byte(a)
    return _xtime(a)


def gf_mul(a, b):
    """Multiply two bytes in the AES finite field."""
    _validate_byte(a)
    _validate_byte(b)
    result = 0
    for _ in range(8):
        if b & 1:
            result ^= a
        a = _xtime(a)
        b >>= 1
    return result


def gf_inv(a):
    """Return the AES field inverse of a, with zero mapped to zero."""
    _validate_byte(a)
    result = 1
    # Nonzero field elements have order dividing 255, so a^-1 = a^254.
    exponent = 254
    while exponent:
        if exponent & 1:
            result = gf_mul(result, a)
        a = gf_mul(a, a)
        exponent >>= 1
    return result
