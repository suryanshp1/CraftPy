"""Stage 8 — Run external programs with arguments."""
from shell_helpers import make_executable, run_cmd, start_shell, temp_env


def test_run_external_program():
    with temp_env() as tmp:
        script = "#!/bin/sh\necho \"ran args=$*\"\n"
        make_executable(tmp, "greet_exe", script)
        with start_shell(extra_path=[tmp]) as sh:
            sh.expect("$ ", timeout=2)
            out = run_cmd(sh, "greet_exe alice bob")
            assert "ran args=alice bob" in out, f"Expected output from greet_exe, got {out!r}"
