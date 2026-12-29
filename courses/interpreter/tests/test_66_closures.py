"""Stage 66 — Closures (functions)."""
from lox_helpers import expect_run


def test_closures():
    src = '''
    fun makeCounter() {
      var i = 0;
      fun count() {
        i = i + 1;
        return i;
      }
      return count;
    }
    var c1 = makeCounter();
    var c2 = makeCounter();
    print c1();
    print c1();
    print c2();
    print c1();
    '''
    expect_run(src, ["1", "2", "1", "3"])
