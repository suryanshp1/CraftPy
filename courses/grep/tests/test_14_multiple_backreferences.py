"""Stage 14 — Multiple backreferences (\\1, \\2, ...)."""
from grep_helpers import assert_match, assert_no_match


def test_matches_multiple_backreferences():
    assert_match(r"(\d+) (\w+) squares and \1 \2 circles", "3 red squares and 3 red circles")
    assert_match(r"(\w\w\w\w) (\d\d\d) is doing \1 \2 times", "grep 101 is doing grep 101 times")
    assert_match(r"([abc]+)-([def]+)=\1:\2", "ab-de=ab:de")


def test_rejects_mismatched_multiple_backreferences():
    assert_no_match(r"(\d+) (\w+) squares and \1 \2 circles", "3 red squares and 4 red circles")
    assert_no_match(r"(\d+) (\w+) squares and \1 \2 circles", "3 red squares and 3 blue circles")
    assert_no_match(r"([abc]+)-([def]+)=\1:\2", "ab-de=de:ab")
