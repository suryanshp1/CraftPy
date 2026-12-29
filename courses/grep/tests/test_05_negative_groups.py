"""Stage 5 — Negative character groups ([^...])."""
from grep_helpers import assert_match, assert_no_match


def test_matches_negative_group():
    assert_match("[^abc]", "cat")
    assert_match("[^abc]", "dog")
    assert_match("[^anb]", "apple")


def test_rejects_when_all_chars_excluded():
    assert_no_match("[^anb]", "banana")
    assert_no_match("[^abc]", "abcabc")
    assert_no_match("[^0-9]", "12345")
