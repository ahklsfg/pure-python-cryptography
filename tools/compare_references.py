"""Print and compare course-library results with independent implementations."""

import hashlib
import hmac
from math import gcd

from Crypto.Cipher import AES
from Crypto.Hash import SHA256
from Crypto.PublicKey import RSA
from Crypto.Signature import pkcs1_15
from Crypto.Util.Padding import pad
from Crypto.Util.number import isPrime
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicNumbers

from cse242crypto import aes, mac, modes, numtheory, rsa
from cse242crypto.sha256 import sha256


def _display(value):
    if isinstance(value, bytes):
        return value.hex()
    return str(value)


def compare(name, actual, expected):
    """Display exact values and stop with a nonzero exit status on mismatch."""
    equal = actual == expected
    print(f"{'PASS' if equal else 'FAIL'} {name}")
    print(f"  Project   {_display(actual)}")
    print(f"  Reference {_display(expected)}")
    if not equal:
        raise SystemExit(1)


def compare_symmetric():
    """Use identical input bytes and mode settings on both sides."""
    key = bytes.fromhex("000102030405060708090a0b0c0d0e0f")
    block = bytes.fromhex("00112233445566778899aabbccddeeff")
    iv = bytes(range(16, 32))
    nonce = bytes(range(8))
    counter = 255
    message = b"CSE242 reference comparison"
    mac_key = bytes(range(80))

    ecb = AES.new(key, AES.MODE_ECB)
    encrypted_block = ecb.encrypt(block)
    compare("AES-128 encrypt / PyCryptodome", aes.encrypt_block(block, key), encrypted_block)
    compare("AES-128 decrypt / PyCryptodome", aes.decrypt_block(encrypted_block, key),
            ecb.decrypt(encrypted_block))

    padded = pad(message, 16)
    ciphertext = AES.new(key, AES.MODE_CBC, iv=iv).encrypt(padded)
    compare("AES-CBC + PKCS#7 / PyCryptodome", modes.cbc_encrypt(key, iv, message), ciphertext)
    compare("AES-CBC decrypt and unpad", modes.cbc_decrypt(key, iv, ciphertext), message)

    ctr = AES.new(key, AES.MODE_CTR, nonce=nonce, initial_value=counter)
    compare("AES-CTR / PyCryptodome",
            modes.ctr_crypt(key, nonce, message, initial_counter=counter), ctr.encrypt(message))
    compare("SHA-256 / hashlib", sha256(message), hashlib.sha256(message).digest())
    compare("HMAC-SHA256 / hmac (80-byte key)", mac.hmac_sha256(mac_key, message),
            hmac.digest(mac_key, message, "sha256"))


def compare_rsa():
    """Use the same freshly generated project key for both implementations."""
    print("Generating an ephemeral 2048-bit demo key…", flush=True)
    public, private = rsa.generate_keypair()
    reference = RSA.construct((public.n, public.e, private.d, private.p, private.q))
    message = b"CSE242 reference comparison"
    signature = rsa.sign(message, private)
    reference_signature = pkcs1_15.new(reference).sign(SHA256.new(message))
    compare("RSA PKCS#1 v1.5 signature / PyCryptodome", signature, reference_signature)
    verifier = RSAPublicNumbers(public.e, public.n).public_key()
    verifier.verify(signature, message, padding.PKCS1v15(), hashes.SHA256())
    print("PASS cryptography verified the project's signature")
    compare("Project verified the PyCryptodome signature",
            rsa.verify(message, reference_signature, public), True)
    compare("Project rejected an edited message", rsa.verify(message + b"!", signature, public), False)

    representative = 42
    ciphertext = rsa.encrypt(representative, public)
    compare("Raw RSA public operation / Python pow", ciphertext, pow(representative, public.e, public.n))
    compare("RSA CRT private operation / Python pow", rsa.decrypt(ciphertext, private),
            pow(ciphertext, private.d, public.n))


def main():
    compare("Extended Euclid gcd / math.gcd", numtheory.egcd(240, 46)[0], gcd(240, 46))
    compare("Modular inverse / Python pow", numtheory.modinv(3, 11), pow(3, -1, 11))
    compare("Modular exponentiation / Python pow", numtheory.modexp(4, 13, 497), pow(4, 13, 497))
    compare("Primality / PyCryptodome", numtheory.is_probable_prime(104729), isPrime(104729))
    compare_symmetric()
    compare_rsa()
    print("All reference comparisons passed.")


if __name__ == "__main__":
    main()
