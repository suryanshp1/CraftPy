"""Stage 28 — Process multiple input lines (-o)."""
from grep_helpers import assert_stdout


def test_only_matching_across_multiple_lines():
    data = "id=10 ok=20\nno numbers\nid=30\n40 and 50\n"
    assert_stdout(r"\d+", "10\n20\n30\n40\n50\n", "-o", input=data, exit_code=0)


def test_only_matching_with_anchors_per_line():
    data = "foo bar\nbaz qux\nfoo end\n"
    assert_stdout("^foo", "foo\nfoo\n", "-o", input=data, exit_code=0)
