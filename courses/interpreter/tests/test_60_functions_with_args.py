"""Stage 60 — Functions with arguments (functions)."""
from lox_helpers import expect_run


def test_functions_with_args():
    src = '''
    fun add(a, b, c) {
      print a + b + c;
    }
    add(1, 2, 3);
    add("x", "y", "z");
    '''
    expect_run(src, ["6", "xyz"])
