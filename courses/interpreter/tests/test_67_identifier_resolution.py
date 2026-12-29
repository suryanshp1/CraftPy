"""Stage 67 — Identifier Resolution (resolving-binding)."""
from lox_helpers import expect_run


def test_static_identifier_resolution():
    src = '''
    var a = "global";
    {
      fun showA() {
        print a;
      }
      showA();
      var a = "block";
      showA();
      print a;
    }
    '''
    expect_run(src, ["global", "global", "block"])
