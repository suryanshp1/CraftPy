"""Stage 28 — Parentheses (evaluating-expressions)."""
from lox_helpers import expect_eval


def test_eval_parentheses():
    expect_eval('("hello")', "hello")
    expect_eval("(((42)))", "42")
    expect_eval("(true)", "true")
