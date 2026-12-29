"""Stage 72 — Storing and printing shell variables with declare."""
from shell_helpers import run_cmd, start_shell


def test_store_and_print_variables():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, 'declare GREETING="hello world"')
        run_cmd(sh, "declare -p GREETING", 'declare -- GREETING="hello world"')
        run_cmd(sh, "declare OPT=a=b")
        run_cmd(sh, "declare -p OPT", 'declare -- OPT="a=b"')
