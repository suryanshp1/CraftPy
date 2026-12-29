"""Stage 6 — Combining character classes."""
from grep_helpers import assert_match, assert_no_match


def test_matches_combined_classes():
    assert_match(r"\d apple", "1 apple")
    assert_match(r"\d apple", "sally has 3 apples")
    assert_match(r"\d\d\d apples", "I got 100 apples from the store")
    assert_match(r"\d \w\w\ws", "4 cats")
    assert_match(r"[abc]\d", "b7")


def test_rejects_mismatched_sequence():
    assert_no_match(r"\d apple", "1 orange")
    assert_no_match(r"\d\d\d apples", "I got 1 apple")
    assert_no_match(r"\d \w\w\ws", "1 dog")
    assert_no_match(r"\d \w\w\ws", "sally has 1 dog")
