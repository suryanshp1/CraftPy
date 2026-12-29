"""Stage 10 — Scanning: Whitespace (base)."""
from lox_helpers import expect_tokens


def test_whitespace():
    expect_tokens("(   \t\r\n  { } )", [
        "LEFT_PAREN ( null",
        "LEFT_BRACE { null",
        "RIGHT_BRACE } null",
        "RIGHT_PAREN ) null",
        "EOF  null",
    ])
