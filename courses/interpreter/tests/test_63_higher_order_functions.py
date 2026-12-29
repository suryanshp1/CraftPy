"""Stage 63 — Higher order functions (functions)."""
from lox_helpers import expect_run


def test_higher_order_functions():
    src = '''
    fun double(n) { return n * 2; }
    fun applyTwice(f, x) {
      return f(f(x));
    }
    print applyTwice(double, 3);
    fun getPrinter() {
      fun show(msg) { print msg; }
      return show;
    }
    getPrinter()("chained");
    '''
    expect_run(src, ["12", "chained"])
