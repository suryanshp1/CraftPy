"""Stage 40 — Print: Multiple statements (statements-and-state)."""
from lox_helpers import expect_run


def test_multiple_print_statements():
    src = '''
    print "one";
    print 2 + 2;
    print false;
    print nil;
    '''
    expect_run(src, ["one", "4", "false", "nil"])
