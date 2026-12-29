"""Stage 13 — Single quotes."""
from shell_helpers import run_cmd, start_shell


def test_single_quotes():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "echo 'hello    world'", "hello    world")
        run_cmd(sh, "echo 'shell''test'", "shelltest")
        run_cmd(sh, "echo hello     world", "hello world")
