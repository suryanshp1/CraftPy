"""Stage 55 — While statements (control-flow)."""
from lox_helpers import expect_run


def test_while_loop():
    src = '''
    var i = 0;
    while (i < 4) {
      print i;
      i = i + 1;
    }
    while (false) print "never";
    '''
    expect_run(src, ["0", "1", "2", "3"])
