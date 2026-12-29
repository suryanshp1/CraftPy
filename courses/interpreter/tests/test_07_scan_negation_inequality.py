"""Stage 7 — Scanning: Negation & inequality operators (base)."""
from lox_helpers import expect_tokens


def test_negation_and_inequality():
    expect_tokens("!!===", [
        "BANG ! null",
        "BANG_EQUAL != null",
        "EQUAL_EQUAL == null",
        "EOF  null",
    ])
    expect_tokens("! !=", [
        "BANG ! null",
        "BANG_EQUAL != null",
        "EOF  null",
    ])
