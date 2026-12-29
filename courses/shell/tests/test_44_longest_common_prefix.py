"""Stage 44 — Longest common prefix for programmable completion."""
from shell_helpers import make_executable, raw_len, run_cmd, start_shell, temp_env, wait_for_line_contains


def test_programmable_lcp():
    with temp_env() as tmp:
        comp = make_executable(tmp, "lcp.sh", "#!/bin/sh\nprintf 'deploy-dev\ndeploy-prod\n'\n")
        with start_shell(cwd=tmp) as sh:
            sh.expect("$ ", timeout=2)
            run_cmd(sh, f"complete -C {comp} myctl")
            off = raw_len(sh)
            sh.send("myctl d\t")
            wait_for_line_contains(sh, off, "myctl deploy-")
