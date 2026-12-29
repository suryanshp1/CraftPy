"""Stage 65 — Write history to file (history -w)."""
from pathlib import Path
from shell_helpers import run_cmd, start_shell, temp_env


def test_history_write_file():
    with temp_env() as tmp:
        hf = Path(tmp) / "hist.txt"
        with start_shell() as sh:
            sh.expect("$ ", timeout=2)
            run_cmd(sh, "echo saved_one")
            run_cmd(sh, f"history -w {hf}")
        lines = hf.read_text().splitlines()
        assert "echo saved_one" in lines, f"Got {lines!r}"
        assert f"history -w {hf}" in lines, f"Got {lines!r}"
