"""Stage 52 — Reaping multiple completed jobs."""
import time
from shell_helpers import run_cmd, start_shell


def test_reap_multiple_jobs():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "sleep 0.1 &")
        run_cmd(sh, "sleep 0.15 &")
        time.sleep(0.35)
        out = run_cmd(sh, "jobs")
        assert "[1]" in out and "[2]" in out and out.count("Done") == 2, f"Got {out!r}"
        out2 = run_cmd(sh, "jobs")
        assert "Done" not in out2
