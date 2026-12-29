"""Stage 68 — Write history to HISTFILE on exit."""
from pathlib import Path
from shell_helpers import run_cmd, start_shell, temp_env


def test_write_histfile_on_exit():
    with temp_env() as tmp:
        hf = Path(tmp) / "exit.hist"
        with start_shell(env={"HISTFILE": str(hf)}) as sh:
            sh.expect("$ ", timeout=2)
            run_cmd(sh, "echo persist_me")
            sh.send_line("exit 0")
            assert sh.wait_exit(timeout=2) == 0
        lines = hf.read_text().splitlines()
        assert "echo persist_me" in lines, f"Got {lines!r}"
