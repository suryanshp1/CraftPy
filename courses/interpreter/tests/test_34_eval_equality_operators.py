"""Stage 34 — Equality Operators (evaluating-expressions)."""
from lox_helpers import expect_eval


def test_eval_equality():
    expect_eval("nil == nil", "true")
    expect_eval("nil == false", "false")
    expect_eval("false == 0", "false")
    expect_eval("true == 1", "false")
    expect_eval('"1" == 1', "false")
    expect_eval('"abc" != "def"', "true")
    expect_eval("42 == 42.0", "true")
