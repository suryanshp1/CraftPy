"""Stage 17 — Number literals (parsing-expressions)."""
from lox_helpers import expect_parse


def test_parse_numbers():
    expect_parse("42", "42.0")
    expect_parse("0.0", "0.0")
    expect_parse("1234.56", "1234.56")
