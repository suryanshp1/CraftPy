"""Stage 73 — Validating variable names in declare."""
from shell_helpers import run_cmd, start_shell


def test_validate_variable_names():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "declare 1bad=val", "not a valid identifier")
        run_cmd(sh, "declare bad-name=val", "not a valid identifier")
        run_cmd(sh, "declare _valid_1=ok")
        run_cmd(sh, "declare -p _valid_1", 'declare -- _valid_1="ok"')
