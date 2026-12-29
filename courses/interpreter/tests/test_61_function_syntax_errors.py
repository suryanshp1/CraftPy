"""Stage 61 — Syntax errors (functions)."""
from lox_helpers import expect_run_error


def test_function_syntax_errors():
    expect_run_error("fun () {}", 65)
    expect_run_error("fun f(a, b { print a; }", 65)
    expect_run_error("fun f() print 1;", 65)
    expect_run_error("f(1, 2;", 65)
