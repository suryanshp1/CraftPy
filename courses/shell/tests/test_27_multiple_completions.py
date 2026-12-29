"""Stage 27 — Multiple completions (double-TAB)."""
from shell_helpers import make_executable, raw_len, start_shell, temp_env, wait_for_bell_since, wait_for_output_since


def test_multiple_completions():
    with temp_env() as tmp:
        make_executable(tmp, "xyz_beta", "#!/bin/sh\necho b\n")
        make_executable(tmp, "xyz_alpha", "#!/bin/sh\necho a\n")
        with start_shell(extra_path=[tmp]) as sh:
            sh.expect("$ ", timeout=2)
            sh.send("xyz_")
            off1 = raw_len(sh)
            sh.send("\t")
            wait_for_bell_since(sh, off1)
            off2 = raw_len(sh)
            sh.send("\t")
            out = wait_for_output_since(sh, off2, "xyz_alpha  xyz_beta", timeout=2)
            assert "$ xyz_" in out
