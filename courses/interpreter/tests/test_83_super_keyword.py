"""Stage 83 — The super keyword (inheritance)."""
from lox_helpers import expect_run


def test_super_keyword():
    src = '''
    class A {
      method() {
        print "A method";
      }
    }
    class B < A {
      method() {
        print "B method";
      }
      test() {
        super.method();
      }
    }
    class C < B {}
    C().test();
    '''
    expect_run(src, ["A method"])
