"""Stage 22 — Match at least n times ({n,})."""
from grep_helpers import assert_match, assert_no_match


def test_matches_at_least_n():
    assert_match("^a{3,}$", "aaa")
    assert_match("^a{3,}$", "aaaaa")
    assert_match(r"^\d{2,}$", "42")
    assert_match(r"^\d{2,}$", "123456")
    assert_match("a{2,}a", "aaa")  # requires backtracking


def test_rejects_fewer_than_n():
    assert_no_match("^a{3,}$", "aa")
    assert_no_match("^a{3,}$", "")
    assert_no_match(r"^\d{2,}$", "7")
