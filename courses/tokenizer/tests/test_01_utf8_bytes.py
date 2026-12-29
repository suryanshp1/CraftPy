"""Stage 1 — UTF-8 bytes: convert text into space-separated UTF-8 byte values."""

from harness import expect_eq
from tokenizer_helpers import parse_int_list, run_ok


def test_ascii_word():
    res = run_ok("bytes", "hello")
    expect_eq(parse_int_list(res.stdout, res.logs), [104, 101, 108, 108, 111], "UTF-8 bytes for 'hello'", res.logs)


def test_empty_string():
    res = run_ok("bytes", "")
    expect_eq(parse_int_list(res.stdout, res.logs), [], "UTF-8 bytes for empty string", res.logs)


def test_multibyte_accented_char():
    res = run_ok("bytes", "café")
    expect_eq(parse_int_list(res.stdout, res.logs), list("café".encode("utf-8")), "UTF-8 bytes for 'café'", res.logs)


def test_emoji_four_bytes():
    res = run_ok("bytes", "😀")
    expect_eq(parse_int_list(res.stdout, res.logs), [240, 159, 152, 128], "UTF-8 bytes for '😀'", res.logs)
