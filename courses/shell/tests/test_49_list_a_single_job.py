"""Stage 49 — Listing a single running job."""
from shell_helpers import run_cmd, start_shell


def test_list_single_job():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "sleep 2 &")
        out = run_cmd(sh, "jobs")
        assert "[1]+" in out and "Running" in out and "sleep 2" in out, f"Unexpected: {out!r}"
