"""Stage 9 — Match one or more times (+)."""
from grep_helpers import assert_match, assert_no_match


def test_matches_one_or_more():
    assert_match("ca+t", "cat")
    assert_match("ca+t", "caaat")
    assert_match("ca+ts", "caaaats")
    assert_match(r"^\d+$", "12345")
    assert_match("a+a", "aaa")  # requires backtracking!


def test_rejects_zero_occurrences():
    assert_no_match("ca+t", "act")
    assert_no_match("ca+t", "ct")
    assert_no_match(r"^\d+$", "12a34")
