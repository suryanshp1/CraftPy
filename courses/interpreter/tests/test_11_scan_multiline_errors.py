"""Stage 11 — Scanning: Multi-line errors (base)."""
from lox_helpers import expect_tokens
from harness import check


def test_multiline_errors():
    res = expect_tokens("# (// comment\n) @\n\n$", [
        "LEFT_PAREN ( null",
        "RIGHT_PAREN ) null",
        "EOF  null",
    ], exit_code=65)
    check("[line 1] Error: Unexpected character: #" in res.stderr, "Expected line 1 error for '#'", res.logs)
    check("[line 2] Error: Unexpected character: @" in res.stderr, "Expected line 2 error for '@'", res.logs)
    check("[line 4] Error: Unexpected character: $" in res.stderr, "Expected line 4 error for '$'", res.logs)
