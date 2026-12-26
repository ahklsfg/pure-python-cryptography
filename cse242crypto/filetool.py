"""Shared local file workflow for the CLI and desktop interface."""

from dataclasses import dataclass
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import perf_counter

from .mac import compare_digest, hmac_sha256
from .modes import cbc_decrypt, cbc_encrypt
from .rsa import PrivateKey, PublicKey, generate_keypair, key_from_dict, key_to_dict
from .rsa import sign_digest, verify_digest
from .sha256 import sha256

__all__ = ["keygen", "protect", "verify", "decrypt", "VerificationError"]

_HEADER = b"CSE2\x01"
_KEY_FILES = ("aes.key", "hmac.key", "rsa_pub.json", "rsa_priv.json")


class VerificationError(ValueError):
    """An artifact failed integrity or format validation."""


@dataclass(frozen=True)
class Protection:
    size: int
    digest: bytes
    tag: bytes
    signature_size: int
    elapsed: float
    paths: tuple[Path, ...]


@dataclass(frozen=True)
class Verification:
    hmac_ok: bool
    signature_ok: bool
    ciphertext_ok: bool

    @property
    def ok(self):
        return self.hmac_ok and self.signature_ok and self.ciphertext_ok


def _write_outputs(outputs, force=False):
    if not force:
        for path, _ in outputs:
            if path.exists() or path.is_symlink():
                raise FileExistsError(f"output already exists: {path}")
    staged = []
    created = []
    try:
        for path, data in outputs:
            with NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
                staged.append((Path(temporary.name), path))
                temporary.write(data)
        for temp, path in staged:
            if force:
                temp.replace(path)
            else:
                os.link(temp, path)
                created.append(path)
    except OSError:
        for path in created:
            path.unlink(missing_ok=True)
        raise
    finally:
        for temp, _ in staged:
            temp.unlink(missing_ok=True)


def keygen(directory, *, regen=False):
    """Create or reuse a complete key set under the selected directory."""
    directory = Path(directory)
    paths = tuple(directory / name for name in _KEY_FILES)
    present = [path.exists() or path.is_symlink() for path in paths]
    if not regen and any(present):
        if not all(present):
            raise ValueError("incomplete key set; restore it or explicitly regenerate it")
        _read_symmetric(directory)
        _read_private(directory)
        return False
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    public, private = generate_keypair()
    public_json = json.dumps(key_to_dict(public), indent=2).encode() + b"\n"
    private_json = json.dumps(key_to_dict(private), indent=2).encode() + b"\n"
    _write_outputs(list(zip(paths, (os.urandom(16), os.urandom(32), public_json, private_json))), regen)
    return True


def _read_symmetric(directory):
    directory = Path(directory)
    aes_key = (directory / "aes.key").read_bytes()
    mac_key = (directory / "hmac.key").read_bytes()
    if len(aes_key) != 16 or len(mac_key) != 32:
        raise ValueError("invalid symmetric key length")
    return aes_key, mac_key


def _read_public(directory):
    key = key_from_dict(json.loads((Path(directory) / "rsa_pub.json").read_bytes()))
    if not isinstance(key, PublicKey):
        raise ValueError("expected an RSA public key")
    return key


def _read_private(directory):
    key = key_from_dict(json.loads((Path(directory) / "rsa_priv.json").read_bytes()))
    if not isinstance(key, PrivateKey) or PublicKey(key.n, key.e) != _read_public(directory):
        raise ValueError("RSA public and private keys do not match")
    return key


def _sidecars(path):
    return tuple(path.with_name(path.name + extension) for extension in (".enc", ".hmac", ".sig"))


def _plaintext(path, aes_key):
    envelope = path.read_bytes()
    if not envelope.startswith(_HEADER) or len(envelope) < len(_HEADER) + 32:
        raise VerificationError("encrypted file could not be verified")
    offset = len(_HEADER)
    try:
        return cbc_decrypt(aes_key, envelope[offset:offset + 16], envelope[offset + 16:])
    except ValueError as error:
        raise VerificationError("encrypted file could not be verified") from error


def _tag(path):
    content = path.read_bytes()
    if len(content) != 65 or not content.endswith(b"\n"):
        return b""
    try:
        digest = bytes.fromhex(content[:-1].decode("ascii"))
    except (ValueError, UnicodeError):
        return b""
    return digest if digest.hex().encode("ascii") == content[:-1] else b""


def protect(path, keys, *, force=False, progress=lambda message: None):
    """Encrypt, authenticate and sign a local file."""
    path = Path(path)
    data = path.read_bytes()
    paths = _sidecars(path)
    if not force and any(item.exists() or item.is_symlink() for item in paths):
        raise FileExistsError("output already exists; use --force to replace it")
    start = perf_counter()
    progress("Preparing keys")
    keygen(keys)
    aes_key, mac_key = _read_symmetric(keys)
    private = _read_private(keys)
    iv = os.urandom(16)
    progress("Encrypting with AES-CBC")
    ciphertext = cbc_encrypt(aes_key, iv, data)
    progress("Authenticating and signing")
    tag = hmac_sha256(mac_key, data)
    digest = sha256(data)
    signature = sign_digest(digest, private)
    progress("Saving artifacts")
    outputs = (_HEADER + iv + ciphertext, tag.hex().encode("ascii") + b"\n", signature)
    _write_outputs(list(zip(paths, outputs)), force)
    return Protection(len(data), digest, tag, len(signature), perf_counter() - start, paths)


def verify(path, keys):
    """Check the original file, authentication and encrypted copy."""
    path = Path(path)
    data = path.read_bytes()
    envelope, tag_file, sig_file = _sidecars(path)
    aes_key, mac_key = _read_symmetric(keys)
    tag_ok = compare_digest(_tag(tag_file), hmac_sha256(mac_key, data))
    sig_ok = verify_digest(sha256(data), sig_file.read_bytes(), _read_public(keys))
    try:
        ciphertext_ok = compare_digest(_plaintext(envelope, aes_key), data)
    except VerificationError:
        ciphertext_ok = False
    return Verification(tag_ok, sig_ok, ciphertext_ok)


def decrypt(path, keys, *, force=False):
    """Verify the recovered plaintext and write it only when authenticated."""
    path = Path(path)
    if path.suffix != ".enc":
        raise ValueError("expected a file with the .enc extension")
    original = path.with_name(path.name[:-4])
    _, tag_file, sig_file = _sidecars(original)
    aes_key, mac_key = _read_symmetric(keys)
    data = _plaintext(path, aes_key)
    if (not compare_digest(_tag(tag_file), hmac_sha256(mac_key, data))
            or not verify_digest(sha256(data), sig_file.read_bytes(), _read_public(keys))):
        raise VerificationError("encrypted file could not be verified")
    output = original.with_name(original.name + ".dec")
    _write_outputs([(output, data)], force)
    return output
