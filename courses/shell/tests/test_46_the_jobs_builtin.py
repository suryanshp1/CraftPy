"""Stage 46 — The jobs builtin."""
from shell_helpers import run_cmd, start_shell


def test_jobs_builtin():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "type jobs", "jobs is a shell builtin")
        out = run_cmd(sh, "jobs")
        assert "command not found" not in out
