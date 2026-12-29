"""Stage 48 — Scopes (statements-and-state)."""
from lox_helpers import expect_run


def test_scopes_and_shadowing():
    src = '''
    var a = "global a";
    var b = "global b";
    {
      var a = "outer a";
      b = "mutated b";
      {
        var a = "inner a";
        print a;
        print b;
      }
      print a;
    }
    print a;
    print b;
    '''
    expect_run(src, ["inner a", "mutated b", "outer a", "global a", "mutated b"])
