"""Stage 56 — For statements (control-flow)."""
from lox_helpers import expect_run


def test_for_loop():
    src = '''
    for (var i = 0; i < 3; i = i + 1) {
      print i;
    }
    var a = 0;
    var temp;
    for (var b = 1; a < 10; b = temp + b) {
      print a;
      temp = a;
      a = b;
    }
    '''
    expect_run(src, ["0", "1", "2", "0", "1", "1", "2", "3", "5", "8"])
