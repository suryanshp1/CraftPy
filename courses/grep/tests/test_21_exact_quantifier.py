"""Stage 21 — Match exactly n times ({n})."""
from grep_helpers import assert_match, assert_no_match


def test_matches_exact_count():
    assert_match("^a{3}$", "aaa")
    assert_match(r"^\d{4}-\d{2}-\d{2}$", "2026-12-29")
    assert_match("ca{2}t", "caat")
    assert_match("^ab{0}c$", "ac")


def test_rejects_wrong_count():
    assert_no_match("^a{3}$", "aa")
    assert_no_match("^a{3}$", "aaaa")
    assert_no_match(r"^\d{4}-\d{2}-\d{2}$", "26-12-29")
    assert_no_match("ca{2}t", "cat")
