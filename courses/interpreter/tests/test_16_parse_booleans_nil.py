"""Stage 16 — Booleans & Nil (parsing-expressions)."""
from lox_helpers import expect_parse


def test_parse_booleans_and_nil():
    expect_parse("true", "true")
    expect_parse("false", "false")
    expect_parse("nil", "nil")
