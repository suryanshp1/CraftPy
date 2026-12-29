"""Stage 7 — Locate executable files on PATH."""
import os
from shell_helpers import make_executable, run_cmd, start_shell, temp_env


def test_type_finds_executable_and_skips_non_exec():
    with temp_env() as tmp:
        d1 = os.path.join(tmp, "bin1")
        d2 = os.path.join(tmp, "bin2")
        os.makedirs(d1)
        os.makedirs(d2)
        # Non-executable file with same name in d1 must be skipped
        non_exec = os.path.join(d1, "my_tool")
        with open(non_exec, "w") as f:
            f.write("#!/bin/sh\necho bad\n")
        exe = make_executable(d2, "my_tool", "#!/bin/sh\necho good\n")
        with start_shell(extra_path=[d1, d2]) as sh:
            sh.expect("$ ", timeout=2)
            run_cmd(sh, "type my_tool", f"my_tool is {exe}")
            run_cmd(sh, "type definitely_missing_xyz", "definitely_missing_xyz: not found")
