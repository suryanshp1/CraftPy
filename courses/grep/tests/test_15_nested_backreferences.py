"""Stage 15 — Nested backreferences."""
from grep_helpers import assert_match, assert_no_match


def test_matches_nested_backreferences():
    assert_match(
        r"('(cat) and \2') is the same as \1",
        "'cat and cat' is the same as 'cat and cat'",
    )
    assert_match(
        r"(([abc]+)-([def]+)) is \1, not ([^xyz]+), \2, or \3",
        "abc-def is abc-def, not efg, abc, or def",
    )
    assert_match(
        r"^((\w+)-(\w+))=\1:\2:\3$",
        "foo-bar=foo-bar:foo:bar",
    )


def test_rejects_mismatched_nested_backreferences():
    assert_no_match(
        r"('(cat) and \2') is the same as \1",
        "'cat and cat' is the same as 'cat and dog'",
    )
    assert_no_match(
        r"(([abc]+)-([def]+)) is \1, not ([^xyz]+), \2, or \3",
        "abc-def is abc-def, not efg, def, or abc",
    )
    assert_no_match(
        r"^((\w+)-(\w+))=\1:\2:\3$",
        "foo-bar=foo-baz:foo:bar",
    )
