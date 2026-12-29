"""Stage 57 — Multi-command pipelines."""
from shell_helpers import run_cmd, start_shell


def test_multi_command_pipeline():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        out = run_cmd(sh, r"echo 'delta alpha charlie bravo' | tr ' ' '\n' | sort | head -n 2")
        lines = [ln.strip() for ln in out.splitlines()[1:] if ln.strip() and ln.strip() != "$"]
        assert lines == ["alpha", "bravo"], f"Got {out!r}"
