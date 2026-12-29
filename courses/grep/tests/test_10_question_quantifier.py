"""Stage 10 — Match zero or one times (?)."""
from grep_helpers import assert_match, assert_no_match


def test_matches_zero_or_one():
    assert_match("dogs?", "dog")
    assert_match("dogs?", "dogs")
    assert_match("colou?r", "color")
    assert_match("colou?r", "colour")
    assert_match("^ca?t$", "ct")
    assert_match("^ca?t$", "cat")


def test_rejects_two_or_more():
    assert_no_match("^dogs?$", "dogss")
    assert_no_match("^ca?t$", "caat")
    assert_no_match("colou?r", "colouur")
