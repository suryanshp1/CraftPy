"""Stage 12 — Alternation (|)."""
from grep_helpers import assert_match, assert_no_match


def test_matches_alternation():
    assert_match("(cat|dog)", "cat")
    assert_match("(cat|dog)", "dog")
    assert_match("a (cat|dog)", "a cat")
    assert_match("a (cat|dog)", "a dog")
    assert_match("^I see \\d+ (cat|dog)s?$", "I see 1 cat")
    assert_match("^I see \\d+ (cat|dog)s?$", "I see 42 dogs")
    assert_match("(a|ab)c", "abc")  # alternation backtracking


def test_rejects_other_values():
    assert_no_match("(cat|dog)", "bird")
    assert_no_match("a (cat|dog)", "a cog")
    assert_no_match("^I see \\d+ (cat|dog)s?$", "I see 2 birds")
