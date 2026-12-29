"""Stage 76 — Invalid usages of 'this' (classes)."""
from lox_helpers import expect_run_error


def test_invalid_this():
    expect_run_error("print this;", 65, "outside of a class")
    expect_run_error("fun notMethod() { print this; }", 65, "outside of a class")
