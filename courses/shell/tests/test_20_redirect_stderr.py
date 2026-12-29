"""Stage 20 — Redirect stderr (2>)."""
import os
from shell_helpers import make_executable, run_cmd, start_shell, temp_env


def test_redirect_stderr():
    with temp_env() as tmp:
        err_file = os.path.join(tmp, "err.txt")
        make_executable(tmp, "both_streams", "#!/bin/sh\necho out_msg\necho err_msg >&2\n")
        with start_shell(cwd=tmp, extra_path=[tmp]) as sh:
            sh.expect("$ ", timeout=2)
            out = run_cmd(sh, f"both_streams 2> {err_file}")
            assert "out_msg" in out
            assert "err_msg" not in out
            assert open(err_file).read().strip() == "err_msg"
