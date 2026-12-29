"""Stage 37 — Runtime Errors: Binary Operators (2/2) (evaluating-expressions)."""
from lox_helpers import expect_eval_error


def test_runtime_error_add_sub():
    expect_eval_error('"foo" + 1', "two numbers or two strings")
    expect_eval_error("true + 1", "two numbers or two strings")
    expect_eval_error('"a" - "b"', "operands must be numbers")
