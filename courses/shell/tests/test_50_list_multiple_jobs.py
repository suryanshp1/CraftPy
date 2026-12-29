"""Stage 50 — Listing multiple background jobs."""
from shell_helpers import run_cmd, start_shell


def test_list_multiple_jobs():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "sleep 3 &")
        run_cmd(sh, "sleep 3 &")
        run_cmd(sh, "sleep 3 &")
        out = run_cmd(sh, "jobs")
        assert "[1] " in out, f"Expected '[1] ' marker, got {out!r}"
        assert "[2]-" in out, f"Expected '[2]-' marker, got {out!r}"
        assert "[3]+" in out, f"Expected '[3]+' marker, got {out!r}"
