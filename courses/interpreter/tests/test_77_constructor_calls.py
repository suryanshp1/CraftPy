"""Stage 77 — Constructor calls (classes)."""
from lox_helpers import expect_run, expect_run_error


def test_constructors():
    src = '''
    class Pair {
      init(a, b) {
        this.a = a;
        this.b = b;
      }
      sum() {
        return this.a + this.b;
      }
    }
    var p = Pair(10, 32);
    print p.sum();
    print p.init(1, 2).sum();
    '''
    expect_run(src, ["42", "3"])
    expect_run_error("class Pair { init(a, b) {} }\nPair(1);", 70, "expected 2 arguments but got 1")
