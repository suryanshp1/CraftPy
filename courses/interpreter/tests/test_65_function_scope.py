"""Stage 65 — Function scope (functions)."""
from lox_helpers import expect_run


def test_function_scope():
    src = '''
    var x = "global";
    fun test(x) {
      var y = x + " local";
      print y;
    }
    test("param");
    print x;
    '''
    expect_run(src, ["param local", "global"])
