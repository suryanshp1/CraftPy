"""Stage 15 — Backslash escaping outside quotes."""
from shell_helpers import run_cmd, start_shell


def test_backslash_outside_quotes():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, r"echo three\ \ \ spaces", "three   spaces")
        run_cmd(sh, r"echo hello\nworld", "hellonworld")
        run_cmd(sh, r"echo \'quoted\'", "'quoted'")
