"""Stage 26 — Executable completion from PATH."""
from shell_helpers import make_executable, raw_len, start_shell, temp_env, wait_for_line_contains


def test_executable_completion():
    with temp_env() as tmp:
        make_executable(tmp, "unique_zebra_tool", "#!/bin/sh\necho hi\n")
        with start_shell(extra_path=[tmp]) as sh:
            sh.expect("$ ", timeout=2)
            off = raw_len(sh)
            sh.send("unique_zeb\t")
            wait_for_line_contains(sh, off, "unique_zebra_tool ")
