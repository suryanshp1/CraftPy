"""Stage 24 — Equality operators (parsing-expressions)."""
from lox_helpers import expect_parse


def test_parse_equality():
    expect_parse('"baz" == "baz"', "(== baz baz)")
    expect_parse("1 != 2 == false", "(== (!= 1.0 2.0) false)")
    expect_parse("1 < 2 == true", "(== (< 1.0 2.0) true)")
