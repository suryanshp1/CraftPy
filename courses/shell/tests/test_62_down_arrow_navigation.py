"""Stage 62 — Down-arrow history navigation."""
from shell_helpers import raw_len, run_cmd, start_shell, wait_for_line_contains, wait_for_line_equals


def test_down_arrow_navigation():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "echo hist_one")
        run_cmd(sh, "echo hist_two")
        sh.send("draft")
        off1 = raw_len(sh)
        sh.send("\x1b[A")
        wait_for_line_contains(sh, off1, "echo hist_two")
        off2 = raw_len(sh)
        sh.send("\x1b[A")
        wait_for_line_contains(sh, off2, "echo hist_one")
        off3 = raw_len(sh)
        sh.send("\x1b[B")
        wait_for_line_contains(sh, off3, "echo hist_two")
        off4 = raw_len(sh)
        sh.send("\x1b[B")
        wait_for_line_equals(sh, off4, "draft")
