"""Stage 43 — Multiple programmable completer candidates."""
from shell_helpers import make_executable, raw_len, run_cmd, start_shell, temp_env, wait_for_bell_since, wait_for_output_since


def test_programmable_multiple_candidates():
    with temp_env() as tmp:
        comp = make_executable(tmp, "multi.sh", "#!/bin/sh\nprintf 'status\nstart\nstop\n'\n")
        with start_shell(cwd=tmp) as sh:
            sh.expect("$ ", timeout=2)
            run_cmd(sh, f"complete -C {comp} myctl")
            sh.send("myctl st")
            off1 = raw_len(sh)
            sh.send("\t")
            wait_for_bell_since(sh, off1)
            off2 = raw_len(sh)
            sh.send("\t")
            out = wait_for_output_since(sh, off2, "start  status  stop", timeout=2)
            assert "$ myctl st" in out
