"""Stage 66 — Append history to file without duplicating."""
from pathlib import Path
from shell_helpers import run_cmd, start_shell, temp_env


def test_history_append_file():
    with temp_env() as tmp:
        hf = Path(tmp) / "hist.txt"
        hf.write_text("echo pre_existing\n")
        with start_shell() as sh:
            sh.expect("$ ", timeout=2)
            run_cmd(sh, "echo cmd_one")
            run_cmd(sh, f"history -a {hf}")
            run_cmd(sh, "echo cmd_two")
            run_cmd(sh, f"history -a {hf}")
        lines = hf.read_text().splitlines()
        assert lines.count("echo pre_existing") == 1
        assert lines.count("echo cmd_one") == 1, f"Duplicated or missing: {lines!r}"
        assert lines.count("echo cmd_two") == 1, f"Duplicated or missing: {lines!r}"
