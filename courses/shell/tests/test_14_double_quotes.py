"""Stage 14 — Double quotes."""
from shell_helpers import run_cmd, start_shell


def test_double_quotes():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, 'echo "hello    world"', "hello    world")
        run_cmd(sh, 'echo "foo""bar"', "foobar")
        run_cmd(sh, """echo "it's fine" """, "it's fine")
