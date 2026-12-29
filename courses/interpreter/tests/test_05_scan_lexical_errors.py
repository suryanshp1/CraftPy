"""Stage 5 — Scanning: Lexical errors (base)."""
from lox_helpers import expect_tokens
from harness import check


def test_lexical_errors():
    res = expect_tokens(",.$(#", [
        "COMMA , null",
        "DOT . null",
        "LEFT_PAREN ( null",
        "EOF  null",
    ], exit_code=65)
    check("[line 1] Error: Unexpected character: $" in res.stderr, "Missing error for '$'", res.logs)
    check("[line 1] Error: Unexpected character: #" in res.stderr, "Missing error for '#'", res.logs)
