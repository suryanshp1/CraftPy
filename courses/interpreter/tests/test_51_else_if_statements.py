"""Stage 51 — Else-if statements (control-flow)."""
from lox_helpers import expect_run


def test_else_if_chain():
    src = '''
    var score = 82;
    if (score >= 90) {
      print "A";
    } else if (score >= 80) {
      print "B";
    } else if (score >= 70) {
      print "C";
    } else {
      print "F";
    }
    '''
    expect_run(src, ["B"])
