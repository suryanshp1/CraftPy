"""Stage 81 — Overriding Methods (inheritance)."""
from lox_helpers import expect_run


def test_overriding_methods():
    src = '''
    class A {
      method() { print "A method"; }
    }
    class B < A {
      method() { print "B method"; }
    }
    A().method();
    B().method();
    '''
    expect_run(src, ["A method", "B method"])
