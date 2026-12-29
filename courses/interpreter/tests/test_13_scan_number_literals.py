"""Stage 13 — Scanning: Number literals (base)."""
from lox_helpers import expect_tokens


def test_number_literals():
    expect_tokens("42 1234.1234 12.0000 0.50", [
        "NUMBER 42 42.0",
        "NUMBER 1234.1234 1234.1234",
        "NUMBER 12.0000 12.0",
        "NUMBER 0.50 0.5",
        "EOF  null",
    ])
    expect_tokens("123.", [
        "NUMBER 123 123.0",
        "DOT . null",
        "EOF  null",
    ])
