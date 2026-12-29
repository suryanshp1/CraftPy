"""Stage 24 — Completion adds trailing space for arguments."""
from shell_helpers import raw_len, start_shell, wait_for_output_since


def test_completion_with_arguments():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        sh.send("ech\t")
        # Immediately type argument without pressing space
        sh.send("hello_space")
        off = raw_len(sh)
        sh.send("\r")
        out = wait_for_output_since(sh, off, "hello_space", timeout=2)
        assert "command not found" not in out
