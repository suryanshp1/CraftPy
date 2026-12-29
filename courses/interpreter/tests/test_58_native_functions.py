"""Stage 58 — Native functions (functions)."""
from lox_helpers import expect_run


def test_native_clock():
    src = '''
    var t = clock();
    print t > 1000000000;
    print clock() >= t;
    print clock;
    '''
    expect_run(src, ["true", "true", "<native fn>"])
