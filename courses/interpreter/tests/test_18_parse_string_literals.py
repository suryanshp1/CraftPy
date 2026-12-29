"""Stage 18 — String literals (parsing-expressions)."""
from lox_helpers import expect_parse


def test_parse_strings():
    expect_parse('"hello"', "hello")
    expect_parse('"foo baz"', "foo baz")
    expect_parse('"123"', "123")
