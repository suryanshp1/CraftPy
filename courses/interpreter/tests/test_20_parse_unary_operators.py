"""Stage 20 — Unary Operators (parsing-expressions)."""
from lox_helpers import expect_parse


def test_parse_unary():
    expect_parse("!true", "(! true)")
    expect_parse("-42", "(- 42.0)")
    expect_parse("!!false", "(! (! false))")
    expect_parse("!-42", "(! (- 42.0))")
