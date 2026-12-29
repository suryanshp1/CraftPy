"""Stage 46 — Assignment operation (statements-and-state)."""
from lox_helpers import expect_run, expect_run_error


def test_assignment():
    src = '''
    var a = 1;
    var b = 2;
    print a = b = 10;
    print a;
    print b;
    '''
    expect_run(src, ["10", "10", "10"])
    expect_run_error("missing = 1;", 70, "undefined variable 'missing'")
    expect_run_error("var a = 1;\nvar b = 2;\na + b = 3;", 65, "invalid assignment target")
