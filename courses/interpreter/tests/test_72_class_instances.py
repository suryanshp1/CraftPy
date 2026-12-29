"""Stage 72 — Class Instances (classes)."""
from lox_helpers import expect_run


def test_class_instances():
    src = '''
    class Bagel {}
    var b = Bagel();
    print b;
    print Bagel();
    '''
    expect_run(src, ["Bagel instance", "Bagel instance"])
