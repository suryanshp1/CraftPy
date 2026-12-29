"""Stage 64 — Runtime errors (functions)."""
from lox_helpers import expect_run_error


def test_function_runtime_errors():
    expect_run_error('"hello"();', 70, "can only call functions and classes")
    expect_run_error("123();", 70, "can only call functions and classes")
    expect_run_error("fun f(a, b) {}\nf(1);", 70, "expected 2 arguments but got 1")
    expect_run_error("clock(1);", 70, "expected 0 arguments but got 1")
