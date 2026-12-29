"""Stage 64 — Read history from file (history -r)."""
from pathlib import Path
from shell_helpers import run_cmd, start_shell, temp_env


def test_history_read_file():
    with temp_env() as tmp:
        hf = Path(tmp) / "hist.txt"
        hf.write_text("echo from_file_1\necho from_file_2\n")
        with start_shell() as sh:
            sh.expect("$ ", timeout=2)
            run_cmd(sh, f"history -r {hf}")
            out = run_cmd(sh, "history")
            assert "echo from_file_1" in out and "echo from_file_2" in out, f"Got {out!r}"
