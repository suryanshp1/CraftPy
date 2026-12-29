"""Stage 51 — Reaping a single completed job."""
import time
from shell_helpers import run_cmd, start_shell


def test_reap_one_job():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "sleep 0.1 &")
        time.sleep(0.25)
        out = run_cmd(sh, "jobs")
        assert "[1]+" in out and "Done" in out and "sleep 0.1" in out, f"Got {out!r}"
        out2 = run_cmd(sh, "jobs")
        assert "Done" not in out2 and "[1]" not in out2
