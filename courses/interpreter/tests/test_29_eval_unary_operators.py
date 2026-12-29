"""Stage 29 — Unary Operators: Negation & Not (evaluating-expressions)."""
from lox_helpers import expect_eval


def test_eval_unary():
    expect_eval("-73", "-73")
    expect_eval("--12.5", "12.5")
    expect_eval("!true", "false")
    expect_eval("!false", "true")
    expect_eval("!nil", "true")
    expect_eval("!0", "false")
    expect_eval('!""', "false")
