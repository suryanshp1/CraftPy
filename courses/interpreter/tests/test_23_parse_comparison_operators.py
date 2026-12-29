"""Stage 23 — Comparison operators (parsing-expressions)."""
from lox_helpers import expect_parse


def test_parse_comparison():
    expect_parse("83 < 99 < 115", "(< (< 83.0 99.0) 115.0)")
    expect_parse("1 + 2 <= 3 * 4", "(<= (+ 1.0 2.0) (* 3.0 4.0))")
    expect_parse("10 >= 5", "(>= 10.0 5.0)")
