"""Stage 1 — Match a literal character."""
from grep_helpers import assert_match, assert_no_match


def test_matches_present_literal():
    assert_match("d", "dog")
    assert_match("a", "apple")
    assert_match("z", "buzz")


def test_rejects_absent_literal():
    assert_no_match("f", "dog")
    assert_no_match("x", "apple")
    assert_no_match("A", "apple")
