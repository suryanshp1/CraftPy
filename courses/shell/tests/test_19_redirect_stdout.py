"""Stage 19 — Redirect stdout (> and 1>)."""
import os
from shell_helpers import run_cmd, start_shell, temp_env


def test_redirect_stdout():
    with temp_env() as tmp:
        out_file = os.path.join(tmp, "out.txt")
        with start_shell(cwd=tmp) as sh:
            sh.expect("$ ", timeout=2)
            run_cmd(sh, f"echo first line > {out_file}")
            assert open(out_file).read().strip() == "first line"
            run_cmd(sh, f"echo second line 1> {out_file}")
            assert open(out_file).read().strip() == "second line"
