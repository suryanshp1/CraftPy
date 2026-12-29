"""Stage 28 — Partial completions (longest common prefix)."""
from shell_helpers import make_executable, raw_len, start_shell, temp_env, wait_for_bell_since, wait_for_line_contains


def test_partial_command_completion():
    with temp_env() as tmp:
        make_executable(tmp, "xyz_fox_one", "#!/bin/sh\necho 1\n")
        make_executable(tmp, "xyz_fox_two", "#!/bin/sh\necho 2\n")
        with start_shell(extra_path=[tmp]) as sh:
            sh.expect("$ ", timeout=2)
            off = raw_len(sh)
            sh.send("xyz_\t")
            wait_for_line_contains(sh, off, "xyz_fox_")
            # Next tab rings bell because no further LCP exists
            off2 = raw_len(sh)
            sh.send("\t")
            wait_for_bell_since(sh, off2)
