"""Stage 75 — Parameter expansion with braces (${VAR})."""
from shell_helpers import run_cmd, start_shell


def test_expand_braces():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "declare FRUIT=apple")
        run_cmd(sh, "echo ${FRUIT}pie", "applepie")
        run_cmd(sh, 'echo "pre_${FRUIT}_post"', "pre_apple_post")
        run_cmd(sh, "echo '${FRUIT}'", "${FRUIT}")
