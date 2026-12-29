"""Stage 44 — Variables: Initialize variables (statements-and-state)."""
from lox_helpers import expect_run


def test_initialize_variables():
    src = '''
    var a;
    var b = 5;
    var c = b * 2;
    print a;
    print c;
    '''
    expect_run(src, ["nil", "10"])
