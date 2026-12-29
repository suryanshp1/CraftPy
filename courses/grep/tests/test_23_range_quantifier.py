"""Stage 23 — Match between n and m times ({n,m})."""
from grep_helpers import assert_match, assert_no_match


def test_matches_between_n_and_m():
    assert_match("^a{2,4}$", "aa")
    assert_match("^a{2,4}$", "aaa")
    assert_match("^a{2,4}$", "aaaa")
    assert_match(r"^\w{3,5}$", "grep")
    assert_match("a{1,3}a", "aa")  # requires backtracking


def test_rejects_outside_range():
    assert_no_match("^a{2,4}$", "a")
    assert_no_match("^a{2,4}$", "aaaaa")
    assert_no_match(r"^\w{3,5}$", "ab")
    assert_no_match(r"^\w{3,5}$", "abcdef")
