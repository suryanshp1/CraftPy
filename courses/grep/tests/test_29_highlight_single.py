"""Stage 29 — Highlight a single match (--color=always)."""
from grep_helpers import assert_stdout, hl


def test_highlights_single_match():
    assert_stdout(
        "cat",
        f"the {hl('cat')} naps\n",
        "--color=always",
        input="the cat naps\n",
        exit_code=0,
    )
    assert_stdout(
        r"\d+",
        f"port {hl('8080')} open\n",
        "--color=always",
        input="port 8080 open\n",
        exit_code=0,
    )
