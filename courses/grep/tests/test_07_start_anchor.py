"""Stage 7 — Start of string anchor (^)."""
from grep_helpers import assert_match, assert_no_match


def test_matches_at_start():
    assert_match("^log", "log")
    assert_match("^log", "logs")
    assert_match(r"^\d", "9 bottles")


def test_rejects_when_not_at_start():
    assert_no_match("^log", "slog")
    assert_no_match("^log", "catalog")
    assert_no_match(r"^\d", "a9")
