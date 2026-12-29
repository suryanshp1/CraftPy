"""Stage 21 — Arithmetic operators (1/2) (parsing-expressions)."""
from lox_helpers import expect_parse


def test_parse_factors():
    expect_parse("16 * 38 / 58", "(/ (* 16.0 38.0) 58.0)")
    expect_parse("6 / 3 / 2", "(/ (/ 6.0 3.0) 2.0)")
    expect_parse("-2 * 3", "(* (- 2.0) 3.0)")
