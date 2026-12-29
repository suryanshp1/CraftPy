"""Stage 4 — Scanning: Other single-character tokens (base)."""
from lox_helpers import expect_tokens


def test_other_single_char_tokens():
    expect_tokens(",.-+;*", [
        "COMMA , null",
        "DOT . null",
        "MINUS - null",
        "PLUS + null",
        "SEMICOLON ; null",
        "STAR * null",
        "EOF  null",
    ])
    expect_tokens("({*.,+*})", [
        "LEFT_PAREN ( null",
        "LEFT_BRACE { null",
        "STAR * null",
        "DOT . null",
        "COMMA , null",
        "PLUS + null",
        "STAR * null",
        "RIGHT_BRACE } null",
        "RIGHT_PAREN ) null",
        "EOF  null",
    ])
