"""Stage 25 — Syntactic errors (parsing-expressions)."""
from lox_helpers import expect_parse_error


def test_parse_syntax_errors():
    expect_parse_error("(1 + 2")
    expect_parse_error("1 +")
    expect_parse_error("1 2")
    expect_parse_error('"foo')
