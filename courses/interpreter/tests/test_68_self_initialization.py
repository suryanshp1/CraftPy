"""Stage 68 — Self Initialization (resolving-binding)."""
from lox_helpers import expect_run_error


def test_self_initialization_error():
    src = '''
    var a = "outer";
    {
      var a = a;
    }
    '''
    expect_run_error(src, 65, "own initializer")
