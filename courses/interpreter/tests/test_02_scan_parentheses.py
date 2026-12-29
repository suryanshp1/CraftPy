"""Stage 2 — Scanning: Parentheses (base)."""
from lox_helpers import expect_tokens


def test_parentheses():
    expect_tokens("(()", [
        "LEFT_PAREN ( null",
        "LEFT_PAREN ( null",
        "RIGHT_PAREN ) null",
        "EOF  null",
    ])
    expect_tokens("())()", [
        "LEFT_PAREN ( null",
        "RIGHT_PAREN ) null",
        "RIGHT_PAREN ) null",
        "LEFT_PAREN ( null",
        "RIGHT_PAREN ) null",
        "EOF  null",
    ])
