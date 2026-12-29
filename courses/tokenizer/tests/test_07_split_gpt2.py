"""Stage 7 — Split like GPT-2: regex pre-tokenization using Python stdlib `re`."""

from harness import expect_eq
from tokenizer_helpers import parse_json_output, run_ok


def _split(text: str) -> list[str]:
    res = run_ok("split", text)
    chunks = parse_json_output(res.stdout, res.logs)
    expect_eq("".join(chunks), text, "concatenation of split chunks", res.logs)
    return chunks


def test_words_punctuation_and_spaces():
    expect_eq(_split("Hello, world!"), ["Hello", ",", " world", "!"], "split chunks")


def test_contractions():
    expect_eq(
        _split("I'm don't it'll you've we're he'd cat's"),
        ["I", "'m", " don", "'t", " it", "'ll", " you", "'ve", " we", "'re", " he", "'d", " cat", "'s"],
        "contraction chunks",
    )


def test_numbers_and_underscore():
    expect_eq(_split("foo_bar 123 456!"), ["foo", "_", "bar", " 123", " 456", "!"], "numbers and underscore")


def test_whitespace_runs():
    expect_eq(_split("hello   world"), ["hello", "  ", " world"], "internal whitespace run")
    expect_eq(_split("hello   "), ["hello", "   "], "trailing whitespace run")
    # Matches official GPT-2: \s+(?!\S) backtracks before 'b', leaving ['\n', '\n']!
    expect_eq(_split("a\n\nb"), ["a", "\n", "\n", "b"], "newlines before word")
    # When followed by a space (or end of string), '\n\n' stays together as one chunk.
    expect_eq(_split("a\n\n b"), ["a", "\n\n", " b"], "newlines before space-prefixed word")


def test_unicode_letters_and_empty():
    expect_eq(_split("café 2026!"), ["café", " 2026", "!"], "Unicode accented word")
    expect_eq(_split(""), [], "empty input")
