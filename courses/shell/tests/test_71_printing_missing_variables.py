"""Stage 71 — Printing missing variables with declare -p."""
from shell_helpers import run_cmd, start_shell


def test_declare_missing_variable():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "declare -p missing_xyz", "declare: missing_xyz: not found")
