"""Stage 74 — Instance Methods (classes)."""
from lox_helpers import expect_run


def test_instance_methods():
    src = '''
    class Bacon {
      eat() {
        print "Crunch crunch crunch!";
      }
    }
    var b = Bacon();
    b.eat();
    '''
    expect_run(src, ["Crunch crunch crunch!"])
