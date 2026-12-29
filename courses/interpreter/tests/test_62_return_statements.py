"""Stage 62 — Return statements (functions)."""
from lox_helpers import expect_run


def test_return_and_recursion():
    src = '''
    fun fib(n) {
      if (n <= 1) return n;
      return fib(n - 2) + fib(n - 1);
    }
    print fib(8);
    fun early() {
      print "before";
      return;
      print "after";
    }
    print early();
    '''
    expect_run(src, ["21", "before", "nil"])
