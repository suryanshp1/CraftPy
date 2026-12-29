"""Stage 30 — Arithmetic Operators (1/2) (evaluating-expressions)."""
from lox_helpers import expect_eval


def test_eval_arithmetic_mul_div():
    expect_eval("6 * 7", "42")
    expect_eval("42 / 5", "8.4")
    expect_eval("10 / 2", "5")
    expect_eval("(2 * 3) / 4", "1.5")
