"""Stage 13 — Single backreference (\\1)."""
from grep_helpers import assert_match, assert_no_match


def test_matches_single_backreference():
    assert_match("(cat) and \\1", "cat and cat")
    assert_match(r"(\w+) and \1", "cat and cat")
    assert_match(r"(\w+) and \1", "dog and dog")
    assert_match(r"([abcd]+) is \1, not [^xyz]+", "abcd is abcd, not efg")
    assert_match(r"^(\w+)=\1$", "foo=foo")


def test_rejects_mismatched_backreference():
    assert_no_match("(cat) and \\1", "cat and dog")
    assert_no_match(r"(\w+) and \1", "cat and dog")
    assert_no_match(r"([abcd]+) is \1, not [^xyz]+", "efgh is efgh, not efg")
    assert_no_match(r"^(\w+)=\1$", "foo=bar")
