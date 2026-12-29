"""Stage 50 — Else statements (control-flow)."""
from lox_helpers import expect_run


def test_else_statements():
    src = '''
    var age = 15;
    if (age >= 18) {
      print "adult";
    } else {
      print "minor";
    }
    if (age < 18) print "yes"; else print "no";
    '''
    expect_run(src, ["minor", "yes"])
