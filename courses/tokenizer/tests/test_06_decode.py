"""Stage 6 — Decode: map token IDs back to the exact UTF-8 string."""

import json

from harness import expect_eq
from tokenizer_helpers import parse_int_list, parse_json_output, run_ok


def _write_merges(tmp_path, merges):
    p = tmp_path / "merges.json"
    p.write_text(json.dumps({"merges": merges, "vocab_size": 256 + len(merges)}), encoding="utf-8")
    return str(p)


def test_decode_basic_merges(tmp_path):
    merges_path = _write_merges(tmp_path, [[97, 97, 256], [256, 97, 257], [257, 98, 258]])
    res = run_ok("decode", merges_path, "258", "100", "258", "97", "99")
    expect_eq(res.stdout, "aaabdaaabac", "decoded string", res.logs)


def test_decode_no_spurious_trailing_newline(tmp_path):
    merges_path = _write_merges(tmp_path, [[104, 105, 256]])
    res = run_ok("decode", merges_path, "256")
    expect_eq(res.stdout_bytes, b"hi", "exact decoded bytes (no trailing newline)", res.logs)


def test_roundtrip_train_encode_decode(tmp_path):
    sample = "Hello, café! 你好 🌍\nSecond line with trailing newline.\n"
    corpus = tmp_path / "corpus.txt"
    corpus.write_text(sample * 4, encoding="utf-8")

    trained = parse_json_output(run_ok("train", "280", str(corpus)).stdout)
    merges_path = tmp_path / "merges.json"
    merges_path.write_text(json.dumps(trained), encoding="utf-8")

    enc = run_ok("encode", str(merges_path), sample)
    ids = parse_int_list(enc.stdout, enc.logs)
    dec = run_ok("decode", str(merges_path), *[str(i) for i in ids])
    expect_eq(dec.stdout_bytes.decode("utf-8"), sample, "round-trip decoded text", dec.logs)


def test_decode_empty_ids(tmp_path):
    merges_path = _write_merges(tmp_path, [[97, 98, 256]])
    res = run_ok("decode", merges_path)
    expect_eq(res.stdout_bytes, b"", "decoded empty ID list", res.logs)


def test_decode_invalid_utf8_does_not_crash(tmp_path):
    merges_path = _write_merges(tmp_path, [])
    res = run_ok("decode", merges_path, "255")
    expect_eq(res.stdout, "\ufffd", "replacement character for invalid UTF-8 byte", res.logs)
