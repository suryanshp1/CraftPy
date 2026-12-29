"""Stage 25 — Missing completions ring the terminal bell."""
from shell_helpers import raw_len, start_shell, wait_for_bell_since


def test_missing_completion_rings_bell():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        sh.send("zzz_nonexistent_cmd")
        off = raw_len(sh)
        sh.send("\t")
        wait_for_bell_since(sh, off)
