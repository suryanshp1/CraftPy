"""Stage 40 — Programmable completion: handling no completions."""
from shell_helpers import make_executable, raw_len, run_cmd, start_shell, temp_env, wait_for_bell_since


def test_programmable_no_completions():
    with temp_env() as tmp:
        comp = make_executable(tmp, "empty_comp.sh", "#!/bin/sh\nexit 0\n")
        with start_shell(cwd=tmp) as sh:
            sh.expect("$ ", timeout=2)
            run_cmd(sh, f"complete -C {comp} myctl")
            sh.send("myctl nope")
            off = raw_len(sh)
            sh.send("\t")
            wait_for_bell_since(sh, off)
