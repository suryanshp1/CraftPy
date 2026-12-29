"""Stage 3 — Scanning: Braces (base)."""
from lox_helpers import expect_tokens


def test_braces():
    expect_tokens("{{}}", [
        "LEFT_BRACE { null",
        "LEFT_BRACE { null",
        "RIGHT_BRACE } null",
        "RIGHT_BRACE } null",
        "EOF  null",
    ])
    expect_tokens("{(})", [
        "LEFT_BRACE { null",
        "LEFT_PAREN ( null",
        "RIGHT_BRACE } null",
        "RIGHT_PAREN ) null",
        "EOF  null",
    ])
