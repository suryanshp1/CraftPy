"""Stage 39 — Programmable completion: single candidate."""
from shell_helpers import make_executable, raw_len, run_cmd, start_shell, temp_env, wait_for_line_contains


def test_programmable_single_completion():
    with temp_env() as tmp:
        comp = make_executable(tmp, "comp.sh", "#!/bin/sh\necho deploy\n")
        with start_shell(cwd=tmp) as sh:
            sh.expect("$ ", timeout=2)
            run_cmd(sh, f"complete -C {comp} myctl")
            off = raw_len(sh)
            sh.send("myctl d\t")
            wait_for_line_contains(sh, off, "myctl deploy ")
