"""Stage 23 — Builtin TAB completion."""
from shell_helpers import raw_len, start_shell, wait_for_line_contains


def test_builtin_completion():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        off = raw_len(sh)
        sh.send("ech\t")
        wait_for_line_contains(sh, off, "echo")
        sh.send("\r")
