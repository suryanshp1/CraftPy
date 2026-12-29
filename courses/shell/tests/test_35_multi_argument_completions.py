"""Stage 35 — Multi-argument filename completion."""
from pathlib import Path
from shell_helpers import raw_len, start_shell, temp_env, wait_for_line_contains


def test_multi_arg_completion():
    with temp_env() as tmp:
        (Path(tmp) / "first_file.txt").write_text("1")
        (Path(tmp) / "second_file.txt").write_text("2")
        with start_shell(cwd=tmp) as sh:
            sh.expect("$ ", timeout=2)
            off = raw_len(sh)
            sh.send("echo first_file.txt sec\t")
            wait_for_line_contains(sh, off, "echo first_file.txt second_file.txt ")
