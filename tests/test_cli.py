"""Exercise the local file commands in separate Python processes."""

import hmac
import json
from pathlib import Path
from random import Random
import shutil
import subprocess
import sys

from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
import pytest


def run(keys, *args):
    return subprocess.run(
        [sys.executable, "-m", "cse242crypto.cli", "--keys", str(keys), *map(str, args)],
        capture_output=True, text=True, timeout=180,
    )


@pytest.fixture(scope="module")
def key_directory(tmp_path_factory):
    directory = tmp_path_factory.mktemp("keys")
    result = run(directory, "keygen")
    assert result.returncode == 0, result.stderr
    return directory


@pytest.mark.parametrize("size", [0, 1, 15, 16, 17, 102400, pytest.param(1048576, marks=pytest.mark.slow)])
def test_v3_cli_round_trip(size, tmp_path, key_directory):
    source = tmp_path / "données.bin"
    data = Random(242).randbytes(size)
    source.write_bytes(data)
    protected = run(key_directory, "protect", source)
    assert protected.returncode == 0, protected.stderr
    assert "SHA-256:" in protected.stdout
    result = run(key_directory, "verify", source)
    assert result.returncode == 0 and result.stdout.count("OK") == 3, result.stderr
    envelope = Path(str(source) + ".enc")
    decrypted = run(key_directory, "decrypt", envelope)
    assert decrypted.returncode == 0, decrypted.stderr
    assert Path(str(source) + ".dec").read_bytes() == data

    content = envelope.read_bytes()
    assert content[:5] == b"CSE2\x01"
    aes_key = (key_directory / "aes.key").read_bytes()
    assert unpad(AES.new(aes_key, AES.MODE_CBC, content[5:21]).decrypt(content[21:]), 16) == data
    mac_key = (key_directory / "hmac.key").read_bytes()
    assert Path(str(source) + ".hmac").read_text().strip() == hmac.digest(mac_key, data, "sha256").hex()
    fields = json.loads((key_directory / "rsa_pub.json").read_bytes())
    public = rsa.RSAPublicNumbers(int(fields["e"], 16), int(fields["n"], 16)).public_key()
    public.verify(Path(str(source) + ".sig").read_bytes(), data, padding.PKCS1v15(), hashes.SHA256())


@pytest.mark.parametrize("suffix", ["", ".enc", ".hmac", ".sig"])
def test_v4_detect_tampering(tmp_path, key_directory, suffix):
    source = tmp_path / "sample"
    source.write_bytes(b"Integrity checks")
    assert run(key_directory, "protect", source).returncode == 0
    target = Path(str(source) + suffix)
    content = target.read_bytes()
    target.write_bytes(content[:-1] + bytes([content[-1] ^ 1]))
    assert run(key_directory, "verify", source).returncode == 1
    if suffix:
        assert run(key_directory, "decrypt", str(source) + ".enc").returncode == 1
        assert not Path(str(source) + ".dec").exists()


def test_v4_filesystem_and_key_errors(tmp_path, key_directory):
    source = tmp_path / "sample"
    assert run(key_directory, "protect", source).returncode == 2
    assert run(key_directory, "protect", tmp_path).returncode == 2
    source.write_bytes(b"test")
    assert run(key_directory, "protect", source).returncode == 0
    assert run(key_directory, "protect", source).returncode == 2
    assert run(key_directory, "protect", source, "--force").returncode == 0
    invalid = tmp_path / "invalid"
    shutil.copytree(key_directory, invalid)
    (invalid / "aes.key").write_bytes(b"short")
    assert run(invalid, "protect", source, "--force").returncode == 2
