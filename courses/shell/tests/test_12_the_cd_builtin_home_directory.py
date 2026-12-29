"""Stage 12 — The cd builtin: home directory (~ and bare cd)."""
import os
from shell_helpers import run_cmd, start_shell, temp_env


def test_cd_home():
    with temp_env() as tmp:
        home = os.path.join(tmp, "home")
        docs = os.path.join(home, "docs")
        os.makedirs(docs)
        real_home = os.path.realpath(home)
        real_docs = os.path.realpath(docs)
        with start_shell(cwd=tmp, env={"HOME": home}) as sh:
            sh.expect("$ ", timeout=2)
            run_cmd(sh, "cd ~")
            run_cmd(sh, "pwd", real_home)
            run_cmd(sh, "cd ~/docs")
            run_cmd(sh, "pwd", real_docs)
            run_cmd(sh, "cd")
            run_cmd(sh, "pwd", real_home)
