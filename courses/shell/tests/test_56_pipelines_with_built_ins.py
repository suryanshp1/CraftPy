"""Stage 56 — Pipelines with built-ins."""
from shell_helpers import run_cmd, start_shell


def test_pipeline_with_builtins():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "echo hello | tr a-z A-Z", "HELLO")
        run_cmd(sh, "type echo | cat", "echo is a shell builtin")
