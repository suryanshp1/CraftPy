"""Stage 80 — Inheriting Methods (inheritance)."""
from lox_helpers import expect_run


def test_inheriting_methods():
    src = '''
    class Doughnut {
      cook() {
        print "Fry until golden brown.";
      }
    }
    class BostonCream < Doughnut {}
    class SpecialCream < BostonCream {}
    SpecialCream().cook();
    '''
    expect_run(src, ["Fry until golden brown."])
