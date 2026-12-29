"""Stage 47 — Starting background jobs with &."""
import re
import time
from shell_helpers import run_cmd, start_shell


def test_start_background_job():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        t0 = time.time()
        out = run_cmd(sh, "sleep 1 &", timeout=1.5)
        elapsed = time.time() - t0
        assert elapsed < 0.8, f"Shell blocked for {elapsed:.2f}s waiting for background job!"
        assert re.search(r"\[1\]\s+\d+", out), f"Expected '[1] <pid>', got {out!r}"
