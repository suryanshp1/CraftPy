"""Stage 78 — Return within constructors (classes)."""
from lox_helpers import expect_run, expect_run_error


def test_return_in_constructors():
    src = '''
    class Early {
      init(flag) {
        this.ok = true;
        if (flag) return;
        this.ok = false;
      }
    }
    print Early(true).ok;
    print Early(false).ok;
    '''
    expect_run(src, ["true", "false"])
    expect_run_error('class Foo { init() { return "val"; } }', 65, "initializer")
    expect_run_error('class Foo { init() { return nil; } }', 65, "initializer")
