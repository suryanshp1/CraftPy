"""Stage 75 — The 'this' keyword (classes)."""
from lox_helpers import expect_run


def test_this_keyword():
    src = '''
    class Cake {
      taste() {
        var adjective = "delicious";
        print "The " + this.flavor + " cake is " + adjective + "!";
      }
    }
    var cake = Cake();
    cake.flavor = "German chocolate";
    var fn = cake.taste;
    fn();
    '''
    expect_run(src, ["The German chocolate cake is delicious!"])
