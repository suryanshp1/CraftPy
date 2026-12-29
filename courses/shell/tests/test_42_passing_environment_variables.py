"""Stage 42 — Passing COMP_LINE and COMP_POINT environment variables."""
from shell_helpers import make_executable, raw_len, run_cmd, start_shell, temp_env, wait_for_line_contains


def test_completer_env_vars():
    with temp_env() as tmp:
        comp = make_executable(
            tmp, "env_comp.sh",
            '#!/bin/sh\necho "${COMP_LINE}|${COMP_POINT}"\n',
        )
        with start_shell(cwd=tmp) as sh:
            sh.expect("$ ", timeout=2)
            run_cmd(sh, f"complete -C {comp} myctl")
            off = raw_len(sh)
            sh.send("myctl one tw\t")
            wait_for_line_contains(sh, off, "myctl one tw|12")
