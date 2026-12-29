"""Stage 20 — Match zero or more times (*)."""
from grep_helpers import assert_match, assert_no_match


def test_matches_zero_or_more():
    assert_match("^ca*t$", "ct")
    assert_match("^ca*t$", "cat")
    assert_match("^ca*t$", "caaaat")
    assert_match("ab*c", "ac")
    assert_match("a*a", "aaa")  # requires backtracking
    assert_match(r"^\d*$", "\n")  # single empty line (echo "")


def test_rejects_non_matching():
    assert_no_match("^ca*t$", "cbt")
    assert_no_match("^ca*t$", "catt")
    assert_no_match(r"^\d*$", "12x")
