"""Stage 6 — Implement type builtin for builtins and missing commands."""
from shell_helpers import run_cmd, start_shell


def test_type_builtins_and_missing():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "type echo", "echo is a shell builtin")
        run_cmd(sh, "type exit", "exit is a shell builtin")
        run_cmd(sh, "type type", "type is a shell builtin")
        run_cmd(sh, "type nonexistent_mango_cmd", "nonexistent_mango_cmd: not found")
