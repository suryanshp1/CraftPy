"""Stage 29 — Basic filename completion."""
from pathlib import Path
from shell_helpers import raw_len, start_shell, temp_env, wait_for_line_contains


def test_file_completion():
    with temp_env() as tmp:
        (Path(tmp) / "unique_report.txt").write_text("hi")
        with start_shell(cwd=tmp) as sh:
            sh.expect("$ ", timeout=2)
            off = raw_len(sh)
            sh.send("cat unique_rep\t")
            wait_for_line_contains(sh, off, "unique_report.txt ")
