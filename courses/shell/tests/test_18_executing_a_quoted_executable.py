"""Stage 18 — Executing a quoted executable."""
from shell_helpers import make_executable, run_cmd, start_shell, temp_env


def test_execute_quoted_executable():
    with temp_env() as tmp:
        make_executable(tmp, "exe with spaces", "#!/bin/sh\necho \"ran:$1\"\n")
        make_executable(tmp, "exe 'sq'", "#!/bin/sh\necho \"sq:$1\"\n")
        with start_shell(extra_path=[tmp]) as sh:
            sh.expect("$ ", timeout=2)
            run_cmd(sh, "'exe with spaces' ok", "ran:ok")
            run_cmd(sh, '"exe \'sq\'" nice', "sq:nice")
