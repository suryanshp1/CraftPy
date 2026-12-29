"""Stage 55 — Dual-command pipeline."""
from shell_helpers import run_cmd, start_shell


def test_dual_command_pipeline():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        out = run_cmd(sh, r"printf 'cherry\napple\nbanana\n' | sort")
        lines = [ln.strip() for ln in out.splitlines() if ln.strip() in ("apple", "banana", "cherry")]
        assert lines == ["apple", "banana", "cherry"], f"Got {out!r}"
