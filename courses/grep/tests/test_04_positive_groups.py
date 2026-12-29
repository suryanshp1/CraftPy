"""Stage 4 — Positive character groups ([...])."""
from grep_helpers import assert_match, assert_no_match


def test_matches_positive_group():
    assert_match("[abc]", "apple")
    assert_match("[abc]", "cab")
    assert_match("[xyz]", "pizza")
    assert_match("[a-z]", "hello")


def test_rejects_outside_positive_group():
    assert_no_match("[abc]", "dog")
    assert_no_match("[abc]", "xyz")
    assert_no_match("[0-9]", "no digits here")
