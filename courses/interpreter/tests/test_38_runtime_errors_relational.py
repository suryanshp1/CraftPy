"""Stage 38 — Runtime Errors: Relational Operators (evaluating-expressions)."""
from lox_helpers import expect_eval_error


def test_runtime_error_relational():
    expect_eval_error('"a" < "b"', "operands must be numbers")
    expect_eval_error("10 >= true", "operands must be numbers")
    expect_eval_error("nil > 0", "operands must be numbers")
