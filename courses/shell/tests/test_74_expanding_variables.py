"""Stage 74 — Expanding $VAR outside quotes and inside double quotes."""
from shell_helpers import run_cmd, start_shell


def test_expand_variables():
    with start_shell(env={"ENV_DEMO": "from_env"}) as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "declare NAME=Alice")
        run_cmd(sh, "echo $NAME", "Alice")
        run_cmd(sh, 'echo "hi $NAME"', "hi Alice")
        run_cmd(sh, "echo '$NAME'", "$NAME")
        run_cmd(sh, r"echo \$NAME", "$NAME")
        run_cmd(sh, "echo $ENV_DEMO", "from_env")
