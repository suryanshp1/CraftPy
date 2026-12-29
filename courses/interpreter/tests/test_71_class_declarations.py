"""Stage 71 — Class Declarations (classes)."""
from lox_helpers import expect_run


def test_class_declarations():
    src = '''
    class Bagel {}
    print Bagel;
    '''
    expect_run(src, ["Bagel"])
