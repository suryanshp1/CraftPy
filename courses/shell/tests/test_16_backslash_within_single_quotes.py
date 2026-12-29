"""Stage 16 — Backslash within single quotes is literal."""
from shell_helpers import run_cmd, start_shell


def test_backslash_inside_single_quotes():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, r"echo 'shell\nscript'", r"shell\nscript")
        run_cmd(sh, r"echo 'a\\b'", r"a\\b")
        run_cmd(sh, r"""echo 'hello\"world'""", r"""hello\"world""")
