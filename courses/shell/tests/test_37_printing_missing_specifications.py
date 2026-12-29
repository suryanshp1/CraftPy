"""Stage 37 — Printing missing completion specifications."""
from shell_helpers import run_cmd, start_shell


def test_complete_missing_spec():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "complete -p missing_tool", "complete: missing_tool: no completion specification")
