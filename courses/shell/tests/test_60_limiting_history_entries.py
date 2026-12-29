"""Stage 60 — Limiting history entries (history n)."""
from shell_helpers import run_cmd, start_shell


def test_limit_history():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "echo one")
        run_cmd(sh, "echo two")
        run_cmd(sh, "echo three")
        out = run_cmd(sh, "history 2")
        assert "echo one" not in out and "echo two" not in out, f"Got {out!r}"
        assert "3  echo three" in out and "4  history 2" in out, f"Got {out!r}"
