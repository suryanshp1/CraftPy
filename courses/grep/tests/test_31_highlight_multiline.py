"""Stage 31 — Highlight matches in multiple lines (--color=always)."""
from grep_helpers import assert_stdout, hl


def test_highlights_across_multiple_lines():
    data = "first 10\nno digits\nsecond 20 and 30\n"
    expected = f"first {hl('10')}\nsecond {hl('20')} and {hl('30')}\n"
    assert_stdout(r"\d+", expected, "--color=always", input=data, exit_code=0)
