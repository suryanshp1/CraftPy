"""Stage 10 — The cd builtin: absolute paths."""
import os
from shell_helpers import run_cmd, start_shell, temp_env


def test_cd_absolute_path():
    with temp_env() as tmp:
        sub = os.path.join(tmp, "alpha", "beta")
        os.makedirs(sub)
        real_sub = os.path.realpath(sub)
        with start_shell() as sh:
            sh.expect("$ ", timeout=2)
            run_cmd(sh, "type cd", "cd is a shell builtin")
            run_cmd(sh, f"cd {sub}")
            out = run_cmd(sh, "pwd")
            assert real_sub in out or sub in out
            run_cmd(sh, f"cd {tmp}/does_not_exist_123", "No such file or directory")
