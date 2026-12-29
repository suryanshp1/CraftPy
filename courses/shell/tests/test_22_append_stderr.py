"""Stage 22 — Append stderr (2>>)."""
import os
from shell_helpers import make_executable, run_cmd, start_shell, temp_env


def test_append_stderr():
    with temp_env() as tmp:
        err = os.path.join(tmp, "err.txt")
        make_executable(tmp, "fail_msg", "#!/bin/sh\necho \"$1\" >&2\n")
        with start_shell(cwd=tmp, extra_path=[tmp]) as sh:
            sh.expect("$ ", timeout=2)
            run_cmd(sh, f"fail_msg err1 2> {err}")
            run_cmd(sh, f"fail_msg err2 2>> {err}")
            assert open(err).read().splitlines() == ["err1", "err2"]
