"""Stage 54 — Recycle job numbers."""
import time
from shell_helpers import run_cmd, start_shell


def test_recycle_job_numbers():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "sleep 0.1 &", "[1]")
        run_cmd(sh, "sleep 3 &", "[2]")
        time.sleep(0.25)
        run_cmd(sh, "jobs", "Done")
        out = run_cmd(sh, "sleep 1 &")
        assert "[1]" in out, f"Expected recycled job ID [1], got {out!r}"
