"""Stage 8 — Match GPT-2: byte-level BPE with GPT-2's `bytes_to_unicode()` + `vocab.bpe` format."""

import json

from harness import expect_eq
from tokenizer_helpers import bytes_to_unicode, parse_int_list, run_ok


def _build_gpt2_fixture(tmp_path, merge_pairs: list[tuple[str, str]]):
    """Create a self-contained GPT-2-style vocab.json and merges.bpe fixture."""
    b2u = bytes_to_unicode()
    vocab: dict[str, int] = {}
    for b in range(256):
        vocab[b2u[b]] = len(vocab)
    for a, b in merge_pairs:
        merged = a + b
        if merged not in vocab:
            vocab[merged] = len(vocab)

    vocab_path = tmp_path / "vocab.json"
    vocab_path.write_text(json.dumps(vocab, ensure_ascii=False), encoding="utf-8")

    bpe_lines = ["#version: 0.2"] + [f"{a} {b}" for a, b in merge_pairs]
    merges_path = tmp_path / "merges.bpe"
    merges_path.write_text("\n".join(bpe_lines) + "\n", encoding="utf-8")

    return str(vocab_path), str(merges_path), vocab, b2u


def test_gpt2_encode_spaces_and_merges(tmp_path):
    b2u = bytes_to_unicode()
    sp = b2u[ord(" ")]  # 'Ġ'
    # Build merges that form: "he", "ll", "hello", " wo", " wor", " world"
    merges = [
        ("H", "e"),
        ("l", "l"),
        ("He", "ll"),
        ("Hell", "o"),
        (sp, "w"),
        (sp + "w", "o"),
        (sp + "wo", "r"),
        (sp + "wor", "l"),
        (sp + "worl", "d"),
    ]
    vocab_path, merges_path, vocab, _ = _build_gpt2_fixture(tmp_path, merges)

    # Pre-token chunks for "Hello, world!": ["Hello", ",", " world", "!"]
    res = run_ok("gpt2-encode", vocab_path, merges_path, "Hello, world!")
    expected = [
        vocab["Hello"],
        vocab[","],
        vocab[sp + "world"],
        vocab["!"],
    ]
    expect_eq(parse_int_list(res.stdout, res.logs), expected, "GPT-2 encoded IDs", res.logs)


def test_gpt2_encode_respects_pretoken_boundaries(tmp_path):
    b2u = bytes_to_unicode()
    sp = b2u[ord(" ")]
    # Even if ("o", ",") is a high-priority merge in merges.bpe, GPT-2 splits "o" and ","
    # into separate pre-tokens so they MUST NOT merge across the boundary!
    merges = [
        ("o", ","),
        (sp, "H"),
        (sp + "H", "i"),
    ]
    vocab_path, merges_path, vocab, _ = _build_gpt2_fixture(tmp_path, merges)

    res = run_ok("gpt2-encode", vocab_path, merges_path, "o, Hi")
    expected = [vocab["o"], vocab[","], vocab[sp + "Hi"]]
    expect_eq(parse_int_list(res.stdout, res.logs), expected, "boundary-respecting GPT-2 IDs", res.logs)


def test_gpt2_encode_newlines_and_utf8_bytes(tmp_path):
    b2u = bytes_to_unicode()
    sp = b2u[ord(" ")]  # 'Ġ'
    nl = b2u[ord("\n")]  # 'Ċ'
    e_bytes = [b2u[b] for b in "é".encode("utf-8")]
    merges = [
        (nl, nl),
        (e_bytes[0], e_bytes[1]),
        (sp, e_bytes[0] + e_bytes[1]),
    ]
    vocab_path, merges_path, vocab, _ = _build_gpt2_fixture(tmp_path, merges)

    # Pre-token chunks for "a\n\n é": ["a", "\n\n", " é"]
    res = run_ok("gpt2-encode", vocab_path, merges_path, "a\n\n é")
    expected = [
        vocab["a"],
        vocab[nl + nl],
        vocab[sp + e_bytes[0] + e_bytes[1]],
    ]
    expect_eq(parse_int_list(res.stdout, res.logs), expected, "newline and UTF-8 GPT-2 IDs", res.logs)


def test_gpt2_encode_rank_order_within_chunk(tmp_path):
    # ("b", "c") has rank 0 (higher priority) than ("a", "b") rank 1.
    merges = [("b", "c"), ("a", "b"), ("a", "bc")]
    vocab_path, merges_path, vocab, _ = _build_gpt2_fixture(tmp_path, merges)

    res = run_ok("gpt2-encode", vocab_path, merges_path, "abc")
    # ("b", "c") merges first -> ["a", "bc"], then ("a", "bc") -> ["abc"]
    expect_eq(parse_int_list(res.stdout, res.logs), [vocab["abc"]], "rank-ordered GPT-2 BPE", res.logs)


def test_gpt2_encode_empty(tmp_path):
    vocab_path, merges_path, _, _ = _build_gpt2_fixture(tmp_path, [("a", "b")])
    res = run_ok("gpt2-encode", vocab_path, merges_path, "")
    expect_eq(parse_int_list(res.stdout, res.logs), [], "empty GPT-2 encoding", res.logs)
