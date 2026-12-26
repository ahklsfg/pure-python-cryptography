"""Shared fixtures and input helpers for V1–V4 tests."""

import json
import os
from pathlib import Path
import random

SEED = 242
N_RANDOM = int(os.environ.get("N_RANDOM", "1000"))
VECTOR_DIR = Path(__file__).with_name("vectors")

_rng = random.Random(SEED)


def unhex(value):
    """Decode a hexadecimal value from a vector."""
    return bytes.fromhex(value)


def rand_bytes(n):
    """Produce reproducible random test input."""
    return _rng.randbytes(n)


def load_vectors(module):
    """Load and validate a module's JSON vectors."""
    path = VECTOR_DIR / f"{module}.json"
    vectors = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(vectors, list):
        raise ValueError(f"{path.name} must contain a list of vectors")
    for index, vector in enumerate(vectors):
        location = f"{path.name}[{index}]"
        for field in ("name", "source"):
            if not isinstance(vector.get(field), str) or not vector[field].strip():
                raise ValueError(f"{location} requires a nonempty {field}")
        for field in ("inputs", "expected"):
            values = vector.get(field)
            if not isinstance(values, dict) or not values:
                raise ValueError(f"{location} requires a nonempty {field} object")
            for label, value in values.items():
                try:
                    unhex(value)
                except (TypeError, ValueError) as error:
                    raise ValueError(
                        f"{location} {field}.{label} requires hexadecimal data"
                    ) from error
    return vectors
