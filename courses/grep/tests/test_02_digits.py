"""Stage 2 — Match digits (\\d)."""
from grep_helpers import assert_match, assert_no_match


def test_matches_digit():
    assert_match(r"\d", "3")
    assert_match(r"\d", "abc123")
    assert_match(r"\d", "0")


def test_rejects_non_digit():
    assert_no_match(r"\d", "apple")
    assert_no_match(r"\d", "___")
    assert_no_match(r"\d", "!@#")
