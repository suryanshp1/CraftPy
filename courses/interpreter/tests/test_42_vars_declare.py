"""Stage 42 — Variables: Declare variables (statements-and-state)."""
from lox_helpers import expect_run


def test_declare_variables():
    src = '''
    var a = 10;
    var b = 32;
    print a + b;
    '''
    expect_run(src, ["42"])
