"""Stage 53 — Logical OR operator (control-flow)."""
from lox_helpers import expect_run


def test_logical_or():
    src = '''
    print "hi" or 2;
    print nil or "yes";
    print false or 0;
    var side = "untouched";
    print true or (side = "changed");
    print side;
    '''
    expect_run(src, ["hi", "yes", "0", "true", "untouched"])
