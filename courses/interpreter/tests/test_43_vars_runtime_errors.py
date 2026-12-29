"""Stage 43 — Variables: Runtime Errors (statements-and-state)."""
from lox_helpers import expect_run_error


def test_undefined_variable_error():
    expect_run_error("print missing;", 70, "undefined variable 'missing'")
    expect_run_error("var x = 1;\nprint x + y;", 70, "undefined variable 'y'")
