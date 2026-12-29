"""Stage 49 — If statements (control-flow)."""
from lox_helpers import expect_run


def test_if_statements():
    src = '''
    if (true) print "yes";
    if (false) print "no";
    if (nil) print "no nil";
    if (0) print "zero is truthy";
    if ("") {
      print "empty string is truthy";
    }
    '''
    expect_run(src, ["yes", "zero is truthy", "empty string is truthy"])
