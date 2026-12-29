"""Stage 31 — Directory completion ends with / and no space."""
from pathlib import Path
from shell_helpers import raw_len, start_shell, temp_env, wait_for_line_equals


def test_directory_completion():
    with temp_env() as tmp:
        (Path(tmp) / "widgets").mkdir()
        with start_shell(cwd=tmp) as sh:
            sh.expect("$ ", timeout=2)
            off = raw_len(sh)
            sh.send("ls widg\t")
            wait_for_line_equals(sh, off, "ls widgets/")
