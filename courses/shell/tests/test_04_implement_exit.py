"""Stage 4 — Implement exit builtin."""
from shell_helpers import start_shell


def test_exit_zero():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        sh.send_line("exit 0")
        assert sh.wait_exit(timeout=2) == 0


def test_exit_nonzero():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        sh.send_line("exit 42")
        assert sh.wait_exit(timeout=2) == 42
