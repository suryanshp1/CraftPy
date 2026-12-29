"""Stage 58 — The history builtin."""
from shell_helpers import run_cmd, start_shell


def test_history_builtin():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "type history", "history is a shell builtin")
