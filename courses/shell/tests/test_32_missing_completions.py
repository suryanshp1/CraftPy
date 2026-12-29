"""Stage 32 — Missing filename completion rings bell."""
from shell_helpers import raw_len, start_shell, temp_env, wait_for_bell_since


def test_missing_filename_completion():
    with temp_env() as tmp:
        with start_shell(cwd=tmp) as sh:
            sh.expect("$ ", timeout=2)
            sh.send("cat no_such_file_xyz")
            off = raw_len(sh)
            sh.send("\t")
            wait_for_bell_since(sh, off)
