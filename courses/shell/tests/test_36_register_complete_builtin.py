"""Stage 36 — Register complete builtin."""
from shell_helpers import run_cmd, start_shell


def test_register_complete_builtin():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "type complete", "complete is a shell builtin")
        out = run_cmd(sh, "complete -W 'start stop restart' myservice")
        assert "command not found" not in out
