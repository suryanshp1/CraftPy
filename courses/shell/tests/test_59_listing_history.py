"""Stage 59 — Listing command history."""
from shell_helpers import run_cmd, start_shell


def test_list_history():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "echo first")
        run_cmd(sh, "echo second")
        out = run_cmd(sh, "history")
        assert "1  echo first" in out, f"Got {out!r}"
        assert "2  echo second" in out, f"Got {out!r}"
        assert "3  history" in out, f"Got {out!r}"
