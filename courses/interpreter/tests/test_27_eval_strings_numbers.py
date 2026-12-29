"""Stage 27 — Literals: Strings & Numbers (evaluating-expressions)."""
from lox_helpers import expect_eval


def test_eval_strings_and_numbers():
    expect_eval("42", "42")
    expect_eval("10.40", "10.4")
    expect_eval('"hello world"', "hello world")
