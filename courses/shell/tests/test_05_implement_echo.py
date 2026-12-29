"""Stage 5 — Implement echo builtin."""
from shell_helpers import run_cmd, start_shell


def test_echo():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "echo hello world", "hello world")
        run_cmd(sh, "echo python shell", "python shell")
