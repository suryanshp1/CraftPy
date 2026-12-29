"""Stage 9 — The pwd builtin."""
import os
from shell_helpers import run_cmd, start_shell, temp_env


def test_pwd_builtin():
    with temp_env() as tmp:
        real = os.path.realpath(tmp)
        with start_shell(cwd=tmp) as sh:
            sh.expect("$ ", timeout=2)
            run_cmd(sh, "type pwd", "pwd is a shell builtin")
            out = run_cmd(sh, "pwd")
            assert real in out or tmp in out, f"Expected {real!r} in {out!r}"
