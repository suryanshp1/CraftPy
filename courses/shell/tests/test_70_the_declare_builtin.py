"""Stage 70 — The declare builtin."""
from shell_helpers import run_cmd, start_shell


def test_declare_builtin():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "type declare", "declare is a shell builtin")
