"""AES-128 block operations."""

from .gf256 import gf_inv, gf_mul, xtime

__all__ = [
    "expand_key",
    "encrypt_block",
    "decrypt_block",
]


def _rotl8(value, count):
    return ((value << count) | (value >> (8 - count))) & 0xFF


def _substitute_byte(value):
    inverse = gf_inv(value)
    return (
        inverse ^ _rotl8(inverse, 1) ^ _rotl8(inverse, 2)
        ^ _rotl8(inverse, 3) ^ _rotl8(inverse, 4) ^ 0x63
    )


def _invert_sbox(sbox):
    inverse = [0] * 256
    for index, value in enumerate(sbox):
        inverse[value] = index
    return tuple(inverse)


SBOX = tuple(_substitute_byte(value) for value in range(256))
INV_SBOX = _invert_sbox(SBOX)

# Compute all nontrivial MixColumns products once from the field arithmetic.
_PRODUCTS = {
    factor: tuple(gf_mul(value, factor) for value in range(256))
    for factor in (1, 2, 3, 9, 11, 13, 14)
}


def _xor(left, right):
    return bytes(a ^ b for a, b in zip(left, right))


def _shift_rows(state, direction):
    # Byte (row, column) is at row + 4 * column in the flat state.
    return bytes(
        state[row + 4 * ((column + direction * row) % 4)]
        for column in range(4)
        for row in range(4)
    )


def _mix_columns(state, factors):
    mixed = bytearray()
    for offset in range(0, 16, 4):
        x, y, z, w = state[offset:offset + 4]
        a, b, c, d = (_PRODUCTS[factor] for factor in factors)
        for _ in range(4):
            mixed.append(a[x] ^ b[y] ^ c[z] ^ d[w])
            # The matrix rows are cyclic right shifts of its first row.
            a, b, c, d = d, a, b, c
    return bytes(mixed)


def expand_key(key16):
    """Expand an AES-128 key into eleven 16-byte round keys."""
    if len(key16) != 16:
        raise ValueError("AES-128 keys must be 16 bytes")
    words = [bytes(key16[offset:offset + 4]) for offset in range(0, 16, 4)]
    round_constant = 1
    for index in range(4, 44):
        word = words[index - 1]
        if index % 4 == 0:
            a, b, c, d = word
            word = bytes((SBOX[b] ^ round_constant, SBOX[c], SBOX[d], SBOX[a]))
            round_constant = xtime(round_constant)
        words.append(_xor(words[index - 4], word))
    return [b"".join(words[index:index + 4]) for index in range(0, 44, 4)]


def encrypt_block(block16, key16):
    """Encrypt a single 16-byte block with AES-128."""
    if len(block16) != 16:
        raise ValueError("AES blocks must be 16 bytes")
    return _encrypt_with_schedule(block16, expand_key(key16))


def _encrypt_with_schedule(block16, round_keys):
    state = _xor(block16, round_keys[0])
    for round_key in round_keys[1:-1]:
        state = _shift_rows(bytes(SBOX[value] for value in state), 1)
        state = _mix_columns(state, (2, 3, 1, 1))
        state = _xor(state, round_key)
    state = _shift_rows(bytes(SBOX[value] for value in state), 1)
    return _xor(state, round_keys[-1])


def decrypt_block(block16, key16):
    """Decrypt a single 16-byte block with AES-128."""
    if len(block16) != 16:
        raise ValueError("AES blocks must be 16 bytes")
    return _decrypt_with_schedule(block16, expand_key(key16))


def _decrypt_with_schedule(block16, round_keys):
    state = _xor(block16, round_keys[-1])
    for round_key in reversed(round_keys[1:-1]):
        state = bytes(INV_SBOX[value] for value in _shift_rows(state, -1))
        state = _xor(state, round_key)
        state = _mix_columns(state, (14, 11, 13, 9))
    state = bytes(INV_SBOX[value] for value in _shift_rows(state, -1))
    return _xor(state, round_keys[0])
