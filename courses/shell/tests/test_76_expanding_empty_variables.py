"""Stage 76 — Expanding unset/empty variables."""
from shell_helpers import run_cmd, start_shell


def test_expand_empty_variables():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "echo a${DEFINITELY_UNSET_99}b", "ab")
        out = run_cmd(sh, "echo $DEFINITELY_UNSET_99")
        body = "\n".join(out.splitlines()[1:])
        assert "DEFINITELY_UNSET_99" not in body and "command not found" not in body, f"Got {out!r}"
