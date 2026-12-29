"""Stage 67 — Read history from HISTFILE on startup."""
from pathlib import Path
from shell_helpers import run_cmd, start_shell, temp_env


def test_read_histfile_on_startup():
    with temp_env() as tmp:
        hf = Path(tmp) / "startup.hist"
        hf.write_text("echo loaded_one\necho loaded_two\n")
        with start_shell(env={"HISTFILE": str(hf)}) as sh:
            sh.expect("$ ", timeout=2)
            out = run_cmd(sh, "history")
            assert "1  echo loaded_one" in out and "2  echo loaded_two" in out, f"Got {out!r}"
