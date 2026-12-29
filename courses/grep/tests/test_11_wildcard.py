"""Stage 11 — Wildcard (.)."""
from grep_helpers import assert_match, assert_no_match


def test_matches_wildcard():
    assert_match("d.g", "dog")
    assert_match("d.g", "d9g")
    assert_match("d.g", "d_g")
    assert_match("g.+gol", "goøö0Ogol")
    assert_match("^...$", "abc")


def test_rejects_non_matching_wildcard():
    assert_no_match("d.g", "cog")
    assert_no_match("d.g", "dg")
    assert_no_match("^...$", "ab")
    assert_no_match("^...$", "abcd")
