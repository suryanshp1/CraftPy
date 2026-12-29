"""Stage 61 — Up-arrow history navigation."""
from shell_helpers import raw_len, run_cmd, start_shell, wait_for_line_contains, wait_for_output_since


def test_up_arrow_navigation():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "echo first_cmd")
        run_cmd(sh, "echo second_cmd")
        off = raw_len(sh)
        sh.send("\x1b[A")
        wait_for_line_contains(sh, off, "echo second_cmd")
        off2 = raw_len(sh)
        sh.send("\x1b[A")
        wait_for_line_contains(sh, off2, "echo first_cmd")
        off3 = raw_len(sh)
        sh.send("\r")
        wait_for_output_since(sh, off3, "first_cmd", timeout=2)
