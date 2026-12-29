"""Stage 27 — Print multiple matches (-o)."""
from grep_helpers import assert_stdout


def test_prints_each_non_overlapping_match_on_own_line():
    assert_stdout(r"\d+", "12\n34\n567\n", "-o", input="a12 b34 c567\n", exit_code=0)
    assert_stdout("aa", "aa\naa\n", "-o", input="aaaaa\n", exit_code=0)
    assert_stdout("cat|dog", "cat\ndog\ncat\n", "-o", input="cat, dog, and cat\n", exit_code=0)
