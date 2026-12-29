"""Stage 8 — Scanning: Relational operators (base)."""
from lox_helpers import expect_tokens


def test_relational_operators():
    expect_tokens("<<=>>=", [
        "LESS < null",
        "LESS_EQUAL <= null",
        "GREATER > null",
        "GREATER_EQUAL >= null",
        "EOF  null",
    ])
    expect_tokens("<> <= >=", [
        "LESS < null",
        "GREATER > null",
        "LESS_EQUAL <= null",
        "GREATER_EQUAL >= null",
        "EOF  null",
    ])
