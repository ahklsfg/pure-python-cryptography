"""Check catalog metadata and run the available standard vectors."""

import pytest

import helpers
from helpers import load_vectors

MODULES = ("numtheory", "gf256", "aes", "aes_internal", "modes", "sha256", "mac", "rsa")


@pytest.mark.parametrize("module", MODULES)
def test_vector_catalog(module):
    load_vectors(module)


def test_vector_requires_source(tmp_path, monkeypatch):
    (tmp_path / "aes.json").write_text(
        '[{"name": "missing source", "inputs": {"key": "00"}, '
        '"expected": {"ciphertext": "00"}}]',
        encoding="utf-8",
    )
    monkeypatch.setattr(helpers, "VECTOR_DIR", tmp_path)
    with pytest.raises(ValueError, match="requires a nonempty source"):
        load_vectors("aes")
