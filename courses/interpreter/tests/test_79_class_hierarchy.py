"""Stage 79 — Class Hierarchy (inheritance)."""
from lox_helpers import expect_run


def test_class_hierarchy():
    src = '''
    class Animal {}
    class Dog < Animal {}
    print Animal;
    print Dog;
    print Dog();
    '''
    expect_run(src, ["Animal", "Dog", "Dog instance"])
