"""Stage 73 — Getters & Setters (classes)."""
from lox_helpers import expect_run, expect_run_error


def test_getters_and_setters():
    src = '''
    class Point {}
    var p = Point();
    p.x = 3;
    p.y = 4;
    print p.x + p.y;
    print p.z = 10;
    '''
    expect_run(src, ["7", "10"])
    expect_run_error('class P {}\nprint P().missing;', 70, "undefined property")
    expect_run_error('"str".foo;', 70, "only instances have properties")
