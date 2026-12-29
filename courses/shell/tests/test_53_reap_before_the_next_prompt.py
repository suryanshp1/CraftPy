"""Stage 53 — Reap completed jobs before the next prompt."""
import time
from shell_helpers import raw_len, run_cmd, start_shell, wait_for_output_since


def test_reap_before_prompt():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "sleep 0.1 &")
        time.sleep(0.25)
        off = raw_len(sh)
        sh.send_line("")
        out = wait_for_output_since(sh, off, "Done", timeout=2)
        assert "[1]+" in out and "sleep 0.1" in out
