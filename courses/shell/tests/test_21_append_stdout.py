"""Stage 21 — Append stdout (>> and 1>>)."""
import os
from shell_helpers import run_cmd, start_shell, temp_env


def test_append_stdout():
    with temp_env() as tmp:
        log = os.path.join(tmp, "log.txt")
        with start_shell(cwd=tmp) as sh:
            sh.expect("$ ", timeout=2)
            run_cmd(sh, f"echo one > {log}")
            run_cmd(sh, f"echo two >> {log}")
            run_cmd(sh, f"echo three 1>> {log}")
            assert open(log).read().splitlines() == ["one", "two", "three"]
