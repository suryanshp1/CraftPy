"""Stage 3 — Match word characters (\\w)."""
from grep_helpers import assert_match, assert_no_match


def test_matches_word_chars():
    assert_match(r"\w", "alpha-num3ric")
    assert_match(r"\w", "FOO")
    assert_match(r"\w", "123")
    assert_match(r"\w", "___")


def test_rejects_non_word_chars():
    assert_no_match(r"\w", "$!?")
    assert_no_match(r"\w", "---")
    assert_no_match(r"\w", "   ")
