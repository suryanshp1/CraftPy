"""Stage 41 — Passing command-line arguments to completer."""
from shell_helpers import make_executable, raw_len, run_cmd, start_shell, temp_env, wait_for_line_contains


def test_completer_positional_args():
    with temp_env() as tmp:
        comp = make_executable(
            tmp, "args_comp.sh",
            '#!/bin/sh\necho "$1:$2:$3"\n',
        )
        with start_shell(cwd=tmp) as sh:
            sh.expect("$ ", timeout=2)
            run_cmd(sh, f"complete -C {comp} myctl")
            off = raw_len(sh)
            sh.send("myctl prev cur\t")
            wait_for_line_contains(sh, off, "myctl:cur:prev ")
