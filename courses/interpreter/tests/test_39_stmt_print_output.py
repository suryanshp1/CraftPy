"""Stage 39 — Print: Generate output (statements-and-state)."""
from lox_helpers import expect_run


def test_print_statement():
    expect_run('print "Hello, World!";', ["Hello, World!"])
    expect_run("print 1 + 2 * 3;", ["7"])
    expect_run("print true;", ["true"])
