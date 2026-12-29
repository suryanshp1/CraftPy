"""Stage 41 — Expression statements (statements-and-state)."""
from lox_helpers import expect_run, expect_run_error


def test_expression_statements():
    expect_run('1 + 2;\n"ignored";\nprint "done";', ["done"])
    expect_run_error('1 + "bad";', 70, "two numbers or two strings")
