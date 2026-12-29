"""Stage 84 — Invalid Usages of the super Keyword (inheritance)."""
from lox_helpers import expect_run_error


def test_invalid_super():
    expect_run_error("super.foo();", 65, "outside of a class")
    expect_run_error("class Lone { m() { super.m(); } }", 65, "no superclass")
    expect_run_error("class A {}\nclass B < A { m() { super.missing(); } }\nB().m();", 70, "undefined property")
    expect_run_error("class A {}\nclass B < A { m() { super; } }", 65)
