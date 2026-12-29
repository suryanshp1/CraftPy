"""Stage 30 — Nested file completion."""
from pathlib import Path
from shell_helpers import raw_len, start_shell, temp_env, wait_for_line_contains


def test_nested_file_completion():
    with temp_env() as tmp:
        nested = Path(tmp) / "alpha" / "beta"
        nested.mkdir(parents=True)
        (nested / "secret.dat").write_text("42")
        with start_shell(cwd=tmp) as sh:
            sh.expect("$ ", timeout=2)
            off = raw_len(sh)
            sh.send("cat alpha/beta/sec\t")
            wait_for_line_contains(sh, off, "alpha/beta/secret.dat ")
