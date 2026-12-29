"""Stage 8 — End of string anchor ($)."""
from grep_helpers import assert_match, assert_no_match


def test_matches_at_end():
    assert_match("dog$", "dog")
    assert_match("dog$", "hotdog")
    assert_match("^cat$", "cat")
    assert_match(r"\d$", "room 42")


def test_rejects_when_not_at_end():
    assert_no_match("dog$", "dogs")
    assert_no_match("dog$", "doggy")
    assert_no_match("^cat$", "cats")
    assert_no_match("^cat$", "scatter")
