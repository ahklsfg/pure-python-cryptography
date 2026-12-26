"""Known answers and field identities for AES arithmetic."""

from random import Random

import pytest

from cse242crypto.gf256 import gf_inv, gf_mul, xtime
from helpers import N_RANDOM, SEED, load_vectors, unhex


@pytest.mark.parametrize("vector", load_vectors("gf256"), ids=lambda vector: vector["name"])
def test_v1_field_examples(vector):
    inputs = {name: int(value, 16) for name, value in vector["inputs"].items()}
    (operation, expected), = vector["expected"].items()
    if operation == "chain":
        value = inputs["a"]
        for reference in unhex(expected):
            value = xtime(value)
            assert value == reference, vector["source"]
    else:
        function = {"product": gf_mul, "inverse": gf_inv}[operation]
        assert function(**inputs) == int(expected, 16), vector["source"]


def _polynomial_product(a, b):
    """Reference multiplication followed by long division by the AES polynomial."""
    product = 0
    for bit in range(8):
        if b & (1 << bit):
            product ^= a << bit
    while product.bit_length() > 8:
        product ^= 0x11B << (product.bit_length() - 9)
    return product


def test_v2_field_properties():
    rng = Random(SEED)
    for case in range(N_RANDOM):
        a, b, c = rng.randbytes(3)
        context = f"{SEED=}, {case=}"
        product = gf_mul(a, b)
        assert product == _polynomial_product(a, b) == gf_mul(b, a), context
        assert gf_mul(product, c) == gf_mul(a, gf_mul(b, c)), context
        assert gf_mul(a, b ^ c) == product ^ gf_mul(a, c), context


def test_v3_field_inverses():
    assert gf_inv(0) == 0
    for value in range(1, 256):
        inverse = gf_inv(value)
        assert gf_mul(value, inverse) == 1
        assert gf_inv(inverse) == value


@pytest.mark.parametrize("value", [-1, 256, 1.5])
def test_v4_field_validation(value):
    for operation, args in [
        (gf_mul, (value, 1)), (gf_mul, (1, value)), (gf_inv, (value,)), (xtime, (value,))
    ]:
        with pytest.raises(ValueError):
            operation(*args)
