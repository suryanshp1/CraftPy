"""Stage 52 — Nested if statements (control-flow)."""
from lox_helpers import expect_run


def test_nested_if_and_dangling_else():
    src = '''
    if (true) if (false) print "a"; else print "b";
    if (false) if (true) print "c"; else print "d";
    print "done";
    '''
    expect_run(src, ["b", "done"])
