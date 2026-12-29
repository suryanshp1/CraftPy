"""Stage 19 — Parentheses (parsing-expressions)."""
from lox_helpers import expect_parse


def test_parse_parentheses():
    expect_parse('("foo")', "(group foo)")
    expect_parse("((true))", "(group (group true))")
    expect_parse("(42.5)", "(group 42.5)")
