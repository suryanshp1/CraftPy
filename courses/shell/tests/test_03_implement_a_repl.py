"""Stage 3 — Implement a REPL."""
from shell_helpers import run_cmd, start_shell


def test_repl_multiple_commands():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "invalid_one", "invalid_one: command not found")
        run_cmd(sh, "invalid_two", "invalid_two: command not found")
        run_cmd(sh, "invalid_three", "invalid_three: command not found")
