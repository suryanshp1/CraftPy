"""Stage 69 — Append history to HISTFILE on exit without duplicates."""
from pathlib import Path
from shell_helpers import run_cmd, start_shell, temp_env


def test_append_histfile_on_exit():
    with temp_env() as tmp:
        hf = Path(tmp) / "append.hist"
        hf.write_text("echo old_entry\n")
        with start_shell(env={"HISTFILE": str(hf)}) as sh:
            sh.expect("$ ", timeout=2)
            run_cmd(sh, "echo new_entry")
            sh.send_line("exit 0")
            assert sh.wait_exit(timeout=2) == 0
        lines = hf.read_text().splitlines()
        assert lines.count("echo old_entry") == 1, f"Got {lines!r}"
        assert "echo new_entry" in lines, f"Got {lines!r}"
