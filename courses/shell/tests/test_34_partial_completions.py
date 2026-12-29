"""Stage 34 — Partial filename completions (LCP)."""
from pathlib import Path
from shell_helpers import raw_len, start_shell, temp_env, wait_for_bell_since, wait_for_line_contains


def test_partial_filename_completion():
    with temp_env() as tmp:
        (Path(tmp) / "doc_spec_v1.md").write_text("1")
        (Path(tmp) / "doc_spec_v2.md").write_text("2")
        with start_shell(cwd=tmp) as sh:
            sh.expect("$ ", timeout=2)
            off = raw_len(sh)
            sh.send("cat doc_\t")
            wait_for_line_contains(sh, off, "doc_spec_v")
            off2 = raw_len(sh)
            sh.send("\t")
            wait_for_bell_since(sh, off2)
