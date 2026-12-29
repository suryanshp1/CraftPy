"""Stage 45 — Variables: Redeclare variables (statements-and-state)."""
from lox_helpers import expect_run


def test_redeclare_global_variable():
    src = '''
    var a = "before";
    print a;
    var a = "after";
    print a;
    var a;
    print a;
    '''
    expect_run(src, ["before", "after", "nil"])
