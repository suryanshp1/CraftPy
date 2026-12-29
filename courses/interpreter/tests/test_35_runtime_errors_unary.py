"""Stage 35 — Runtime Errors: Unary Operators (evaluating-expressions)."""
from lox_helpers import expect_eval_error


def test_runtime_error_unary():
    expect_eval_error('-"hello"', "operand must be a number")
    expect_eval_error("-true", "operand must be a number")
    expect_eval_error("-nil", "operand must be a number")
