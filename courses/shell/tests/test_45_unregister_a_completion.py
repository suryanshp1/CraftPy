"""Stage 45 — Unregister a completion spec (complete -r)."""
from shell_helpers import run_cmd, start_shell


def test_unregister_completion():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "complete -W 'a b' myctl")
        run_cmd(sh, "complete -p myctl", "complete -W 'a b' myctl")
        run_cmd(sh, "complete -r myctl")
        run_cmd(sh, "complete -p myctl", "complete: myctl: no completion specification")
