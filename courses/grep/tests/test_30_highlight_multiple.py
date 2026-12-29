"""Stage 30 — Highlight multiple matches (--color=always)."""
from grep_helpers import assert_stdout, hl


def test_highlights_multiple_matches_on_one_line():
    assert_stdout(
        "cat",
        f"{hl('cat')} and {hl('cat')} and {hl('cat')}\n",
        "--color=always",
        input="cat and cat and cat\n",
        exit_code=0,
    )
    assert_stdout(
        r"\d+",
        f"x={hl('12')}, y={hl('345')}\n",
        "--color=always",
        input="x=12, y=345\n",
        exit_code=0,
    )
