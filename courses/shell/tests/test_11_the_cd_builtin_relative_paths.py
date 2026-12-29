"""Stage 11 — The cd builtin: relative paths."""
import os
from shell_helpers import run_cmd, start_shell, temp_env


def test_cd_relative_paths():
    with temp_env() as tmp:
        os.makedirs(os.path.join(tmp, "dir1", "nested"))
        os.makedirs(os.path.join(tmp, "dir2"))
        real_tmp = os.path.realpath(tmp)
        with start_shell(cwd=tmp) as sh:
            sh.expect("$ ", timeout=2)
            run_cmd(sh, "cd ./dir1/nested")
            run_cmd(sh, "pwd", os.path.join(real_tmp, "dir1", "nested"))
            run_cmd(sh, "cd ../..")
            run_cmd(sh, "pwd", real_tmp)
            run_cmd(sh, "cd dir2")
            run_cmd(sh, "pwd", os.path.join(real_tmp, "dir2"))
