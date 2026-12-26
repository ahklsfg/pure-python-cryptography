"""Enforce the course restrictions on library source."""

import ast
from pathlib import Path

import pytest

PACKAGE = Path(__file__).resolve().parents[1] / "cse242crypto"
FORBIDDEN_IMPORTS = {
    "hashlib", "hmac", "cryptography", "Crypto", "pycryptodome",
    "random", "sympy", "gmpy2", "math",
}


def _integer_literal(node):
    if isinstance(node, ast.Constant) and type(node.value) is int:
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        operand = _integer_literal(node.operand)
        if operand is not None:
            return -operand if isinstance(node.op, ast.USub) else operand
    return None


def _violation(node):
    if isinstance(node, ast.Import):
        imports = [alias.name for alias in node.names]
    elif isinstance(node, ast.ImportFrom) and node.level == 0:
        imports = [node.module or ""]
    else:
        imports = []
    for name in imports:
        if name.split(".")[0] in FORBIDDEN_IMPORTS:
            return f"forbidden import {name}"
    if isinstance(node, ast.Attribute) and node.attr == "gcd":
        return "forbidden .gcd attribute"
    if isinstance(node, ast.Call):
        function = node.func
        is_pow = (
            isinstance(function, ast.Name) and function.id == "pow"
            or isinstance(function, ast.Attribute) and function.attr == "pow"
        )
        if is_pow:
            keywords = {item.arg: item.value for item in node.keywords}
            if len(node.args) >= 3 or "mod" in keywords:
                return "forbidden modular pow()"
            exponent_node = node.args[1] if len(node.args) >= 2 else keywords.get("exp")
            exponent = _integer_literal(exponent_node)
            if exponent is not None and exponent < 0:
                return "forbidden negative exponent in pow()"
    if isinstance(node, (ast.List, ast.Tuple)) and len(node.elts) == 256:
        if all(_integer_literal(item) is not None for item in node.elts):
            return "256-entry integer table must be computed"
    return None


def violations(source):
    """Return violations with their line numbers."""
    for node in ast.walk(ast.parse(source)):
        message = _violation(node)
        if message:
            yield f"{node.lineno}: {message}"


def test_library_compliance():
    errors = [
        f"{path.relative_to(PACKAGE.parent)}:{error}"
        for path in sorted(PACKAGE.rglob("*.py"))
        for error in violations(path.read_text(encoding="utf-8"))
    ]
    assert not errors, "\n".join(errors)


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("import hashlib as hash_module", "forbidden import hashlib"),
        ("from Crypto.Cipher import AES", "forbidden import Crypto.Cipher"),
        ("m.gcd(a, b)", "forbidden .gcd attribute"),
        ("pow(a, b, m)", "forbidden modular pow()"),
        ("pow(a, b, mod=m)", "forbidden modular pow()"),
        ("pow(a, exp=-1)", "forbidden negative exponent in pow()"),
        ("[" + ",".join(map(str, range(256))) + "]", "256-entry integer table"),
    ],
)
def test_compliance_rejects_forbidden_source(source, message):
    assert any(message in error for error in violations(source))
