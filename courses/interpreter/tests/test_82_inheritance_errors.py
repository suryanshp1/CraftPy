"""Stage 82 — Inheritance errors (inheritance)."""
from lox_helpers import expect_run_error


def test_inheritance_errors():
    expect_run_error("class Oops < Oops {}", 65, "inherit from itself")
    expect_run_error('var NotAClass = "nope";\nclass Sub < NotAClass {}', 70, "superclass must be a class")
    expect_run_error("var x = 42;\nclass Sub < x {}", 70, "superclass must be a class")
