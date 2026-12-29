"""Stage 63 — Executing commands from history (!n)."""
from shell_helpers import run_cmd, start_shell


def test_execute_from_history():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "echo magic_replay")
        run_cmd(sh, "echo filler")
        out = run_cmd(sh, "!1")
        assert "echo magic_replay" in out and "magic_replay" in out, f"Got {out!r}"
