"""Stage 17 — Backslash within double quotes."""
from shell_helpers import run_cmd, start_shell


def test_backslash_inside_double_quotes():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, r"""echo "hello\"world" """, 'hello"world')
        run_cmd(sh, r"""echo "a\\b" """, r"a\b")
        run_cmd(sh, r"""echo "a\nb" """, r"a\nb")
