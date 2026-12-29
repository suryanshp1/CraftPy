"""Stage 36 — Runtime Errors: Binary Operators (1/2) (evaluating-expressions)."""
from lox_helpers import expect_eval_error


def test_runtime_error_mul_div():
    expect_eval_error('"foo" * 3', "operands must be numbers")
    expect_eval_error("10 / false", "operands must be numbers")
    expect_eval_error('"a" / "b"', "operands must be numbers")
