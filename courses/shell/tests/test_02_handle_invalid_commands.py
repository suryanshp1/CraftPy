"""Stage 2 — Handle invalid commands."""
from shell_helpers import start_shell


def test_invalid_command():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        sh.send_line("invalid_grape_cmd")
        sh.expect("invalid_grape_cmd: command not found", timeout=2)
