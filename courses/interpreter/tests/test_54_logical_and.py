"""Stage 54 — Logical AND operator (control-flow)."""
from lox_helpers import expect_run


def test_logical_and():
    src = '''
    print "a" and "b";
    print false and "b";
    print nil and 1;
    print true or false and false;
    var side = "untouched";
    print false and (side = "changed");
    print side;
    '''
    expect_run(src, ["b", "false", "nil", "true", "false", "untouched"])
