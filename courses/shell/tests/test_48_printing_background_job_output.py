"""Stage 48 — Printing background job output."""
from shell_helpers import make_executable, run_cmd, start_shell, temp_env


def test_background_job_output():
    with temp_env() as tmp:
        make_executable(tmp, "bg_say", "#!/bin/sh\nsleep 0.1\necho bg_hello_world\n")
        with start_shell(extra_path=[tmp]) as sh:
            sh.expect("$ ", timeout=2)
            run_cmd(sh, "bg_say &")
            sh.expect("bg_hello_world", timeout=2)
