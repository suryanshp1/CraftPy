"""Stage 57 — Syntactic errors (control-flow)."""
from lox_helpers import expect_run_error


def test_control_flow_syntax_errors():
    expect_run_error('if true print "no parens";', 65)
    expect_run_error('while (true print "no rparen";', 65)
    expect_run_error('for (var i = 0; i < 3) print i;', 65)
    expect_run_error('if (true) var x = 1;', 65)
