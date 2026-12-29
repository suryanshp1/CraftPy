"""Stage 26 — Literals: Booleans & Nil (evaluating-expressions)."""
from lox_helpers import expect_eval


def test_eval_booleans_and_nil():
    expect_eval("true", "true")
    expect_eval("false", "false")
    expect_eval("nil", "nil")
