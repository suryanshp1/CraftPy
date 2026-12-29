"""Stage 47 — Block syntax (statements-and-state)."""
from lox_helpers import expect_run, expect_run_error


def test_block_syntax():
    src = '''
    {
      print "first";
      {
        print "nested";
      }
    }
    {}
    print "after";
    '''
    expect_run(src, ["first", "nested", "after"])
    expect_run_error('{ print "unclosed";', 65)
