"""Stage 9 — Scanning: Division operator & comments (base)."""
from lox_helpers import expect_tokens


def test_division_and_comments():
    expect_tokens("()// Comment", [
        "LEFT_PAREN ( null",
        "RIGHT_PAREN ) null",
        "EOF  null",
    ])
    expect_tokens("/ () // skip me\n+", [
        "SLASH / null",
        "LEFT_PAREN ( null",
        "RIGHT_PAREN ) null",
        "PLUS + null",
        "EOF  null",
    ])
