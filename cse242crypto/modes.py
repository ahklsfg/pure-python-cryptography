"""AES-CBC, AES-CTR and PKCS#7 padding."""

from .aes import _decrypt_with_schedule, _encrypt_with_schedule, _xor, expand_key

__all__ = ["pkcs7_pad", "pkcs7_unpad", "cbc_encrypt", "cbc_decrypt", "ctr_crypt"]

_BLOCK = 16
_COUNTER_LIMIT = 1 << 64


def _check_padding_size(block):
    if not isinstance(block, int) or not 1 <= block <= 255:
        raise ValueError("padding block size must be from 1 to 255")


def pkcs7_pad(data, block=16):
    """Append between one byte and one block of padding."""
    _check_padding_size(block)
    count = block - len(data) % block
    return bytes(data) + bytes([count]) * count


def pkcs7_unpad(data, block=16):
    """Remove PKCS#7 padding, rejecting malformed input."""
    _check_padding_size(block)
    if not data or len(data) % block:
        raise ValueError("invalid PKCS#7 padding")
    count = data[-1]
    if not 1 <= count <= block or data[-count:] != bytes([count]) * count:
        raise ValueError("invalid PKCS#7 padding")
    return bytes(data[:-count])


def cbc_encrypt(key, iv, plaintext):
    """PKCS#7-pad and CBC-encrypt plaintext."""
    if len(iv) != _BLOCK:
        raise ValueError("CBC IV must be 16 bytes")
    keys = expand_key(key)
    padded = pkcs7_pad(plaintext)
    previous = iv
    output = bytearray()
    for offset in range(0, len(padded), _BLOCK):
        previous = _encrypt_with_schedule(_xor(padded[offset:offset + _BLOCK], previous), keys)
        output.extend(previous)
    return bytes(output)


def cbc_decrypt(key, iv, ciphertext):
    """CBC-decrypt and remove PKCS#7 padding."""
    if len(iv) != _BLOCK:
        raise ValueError("CBC IV must be 16 bytes")
    if not ciphertext or len(ciphertext) % _BLOCK:
        raise ValueError("CBC ciphertext must contain complete blocks")
    keys = expand_key(key)
    previous = iv
    output = bytearray()
    for offset in range(0, len(ciphertext), _BLOCK):
        block = ciphertext[offset:offset + _BLOCK]
        output.extend(_xor(_decrypt_with_schedule(block, keys), previous))
        previous = block
    return pkcs7_unpad(output)


def ctr_crypt(key, nonce8, data, *, initial_counter=0):
    """Apply AES-CTR with an eight-byte nonce and big-endian 64-bit counter."""
    if len(nonce8) != 8:
        raise ValueError("CTR nonce must be 8 bytes")
    if not 0 <= initial_counter < _COUNTER_LIMIT:
        raise ValueError("CTR initial counter must be an unsigned 64-bit integer")
    keys = expand_key(key)
    counter = initial_counter
    output = bytearray()
    for offset in range(0, len(data), _BLOCK):
        counter_block = bytes(nonce8) + counter.to_bytes(8, "big")
        stream = _encrypt_with_schedule(counter_block, keys)
        output.extend(_xor(data[offset:offset + _BLOCK], stream))
        counter = (counter + 1) % _COUNTER_LIMIT
    return bytes(output)
