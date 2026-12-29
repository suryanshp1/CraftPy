"""Stage 33 — Relational Operators (evaluating-expressions)."""
from lox_helpers import expect_eval


def test_eval_relational():
    expect_eval("10 < 20", "true")
    expect_eval("20 <= 20", "true")
    expect_eval("5 > 10", "false")
    expect_eval("5 >= 4", "true")
