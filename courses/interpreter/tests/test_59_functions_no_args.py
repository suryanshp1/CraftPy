"""Stage 59 — Functions without arguments (functions)."""
from lox_helpers import expect_run


def test_functions_no_args():
    src = '''
    fun greet() {
      print "hello";
    }
    print greet;
    greet();
    print greet();
    '''
    expect_run(src, ["<fn greet>", "hello", "hello", "nil"])
