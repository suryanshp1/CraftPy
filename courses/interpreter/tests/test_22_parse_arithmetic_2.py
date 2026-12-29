"""Stage 22 — Arithmetic operators (2/2) (parsing-expressions)."""
from lox_helpers import expect_parse


def test_parse_terms():
    expect_parse("52 + 80 - 94", "(- (+ 52.0 80.0) 94.0)")
    expect_parse("1 + 2 * 3", "(+ 1.0 (* 2.0 3.0))")
    expect_parse("(1 + 2) * 3", "(* (group (+ 1.0 2.0)) 3.0)")
