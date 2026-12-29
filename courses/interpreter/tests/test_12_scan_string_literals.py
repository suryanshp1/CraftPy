"""Stage 12 — Scanning: String literals (base)."""
from lox_helpers import expect_tokens
from harness import check


def test_string_literals():
    expect_tokens('"foo baz"', [
        'STRING "foo baz" foo baz',
        "EOF  null",
    ])
    expect_tokens('"hello\\nworld"', [
        'STRING "hello\\nworld" hello\\nworld',
        "EOF  null",
    ])
    res = expect_tokens('"unterminated', ["EOF  null"], exit_code=65)
    check("Unterminated string." in res.stderr, "Expected unterminated string error", res.logs)
