"""Stage 31 — Arithmetic Operators (2/2) (evaluating-expressions)."""
from lox_helpers import expect_eval


def test_eval_arithmetic_add_sub():
    expect_eval("20 + 74 - (-(14 - 33))", "75")
    expect_eval("1 + 2 * 3 - 4", "3")
    expect_eval("1.5 + 2.5", "4")
