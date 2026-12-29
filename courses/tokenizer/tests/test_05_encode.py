"""Stage 5 — Encode: apply learned BPE merges in priority order."""

import json

from harness import expect_eq
from tokenizer_helpers import parse_int_list, run_ok


def _write_merges(tmp_path, merges):
    p = tmp_path / "merges.json"
    p.write_text(json.dumps({"merges": merges, "vocab_size": 256 + len(merges)}), encoding="utf-8")
    return str(p)


def test_encode_applies_merges_in_order(tmp_path):
    # Classical "aaabdaaabac" merges
    merges_path = _write_merges(tmp_path, [[97, 97, 256], [256, 97, 257], [257, 98, 258]])
    res = run_ok("encode", merges_path, "aaabdaaabac")
    expect_eq(parse_int_list(res.stdout, res.logs), [258, 100, 258, 97, 99], "encoded IDs", res.logs)


def test_encode_respects_rank_priority(tmp_path):
    # Merge (98, 99) -> 256 has higher priority (rank 0) than (97, 98) -> 257 (rank 1).
    merges_path = _write_merges(tmp_path, [[98, 99, 256], [97, 98, 257]])
    res = run_ok("encode", merges_path, "abc")
    expect_eq(parse_int_list(res.stdout, res.logs), [97, 256], "priority-ordered merge result", res.logs)


def test_encode_utf8_and_unmerged_bytes(tmp_path):
    merges_path = _write_merges(tmp_path, [[97, 98, 256]])
    res = run_ok("encode", merges_path, "ab😀")
    expected = [256] + list("😀".encode("utf-8"))
    expect_eq(parse_int_list(res.stdout, res.logs), expected, "encoded UTF-8 with emoji", res.logs)


def test_encode_empty_text(tmp_path):
    merges_path = _write_merges(tmp_path, [[97, 98, 256]])
    res = run_ok("encode", merges_path, "")
    expect_eq(parse_int_list(res.stdout, res.logs), [], "encoded empty string", res.logs)
