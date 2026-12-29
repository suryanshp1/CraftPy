"""Stage 32 — String Concatenation (evaluating-expressions)."""
from lox_helpers import expect_eval


def test_eval_string_concat():
    expect_eval('"hello" + " " + "world!"', "hello world!")
    expect_eval('"foo" + "bar"', "foobar")
    expect_eval('"" + "x"', "x")
