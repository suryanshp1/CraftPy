"""Stage 8 — Semantic query cache simulator with TTL and token + char 3-gram cosine."""

import tempfile

from harness import check, expect_eq
from rag_helpers import expect_close, parse_json_output, ref_query_vec, run_ok, write_jsonl


def _sim(q1: str, q2: str) -> float:
    a, b = ref_query_vec(q1), ref_query_vec(q2)
    return sum(v * b[k] for k, v in a.items() if k in b)


def test_cache_hit_miss_and_ttl_expiry():
    events = [
        {"ts": 0, "query": "reset password", "answer": "Use the forgot-password link."},
        {"ts": 10, "query": "reset my password", "answer": "ignored-on-hit"},
        {"ts": 15, "query": "delete account permanently", "answer": "Go to billing > danger zone."},
        {"ts": 120, "query": "reset my password", "answer": "Fresh answer after TTL."},
        {"ts": 130, "query": "reset password", "answer": "ignored-on-second-hit"},
    ]
    with tempfile.TemporaryDirectory() as tmp:
        path = write_jsonl(tmp, "queries.jsonl", events)
        res = run_ok("cache-sim", path, "--threshold", "0.70", "--ttl", "60")
        got = parse_json_output(res.stdout, res.logs)
        expect_eq(len(got), 5, "event count", res.logs)

        expect_eq(got[0]["event"], "MISS", "event 0", res.logs)
        expect_eq(got[0]["matched_query"], None, "event 0 matched_query", res.logs)
        expect_eq(got[0]["answer"], "Use the forgot-password link.", "event 0 answer", res.logs)

        expect_eq(got[1]["event"], "HIT", "event 1 paraphrase should hit", res.logs)
        expect_eq(got[1]["matched_query"], "reset password", "event 1 matched_query", res.logs)
        expect_eq(got[1]["answer"], "Use the forgot-password link.", "event 1 returns cached answer", res.logs)
        expect_close(got[1]["similarity"], _sim("reset password", "reset my password"), "event 1 similarity", res.logs)

        expect_eq(got[2]["event"], "MISS", "unrelated query misses", res.logs)
        check(got[2]["similarity"] < 0.70, f"expected low similarity for unrelated query, got {got[2]}", res.logs)

        expect_eq(got[3]["event"], "MISS", "expired entry misses after TTL=60", res.logs)
        expect_eq(got[3]["matched_query"], None, "event 3 matched_query", res.logs)
        expect_eq(got[3]["answer"], "Fresh answer after TTL.", "event 3 stores fresh answer", res.logs)

        expect_eq(got[4]["event"], "HIT", "subsequent paraphrase hits fresh entry", res.logs)
        expect_eq(got[4]["matched_query"], "reset my password", "event 4 matched_query", res.logs)
        expect_eq(got[4]["answer"], "Fresh answer after TTL.", "event 4 cached answer", res.logs)


def test_cache_exact_ttl_boundary_is_unexpired():
    events = [
        {"ts": 100, "query": "billing invoice", "answer": "a1"},
        {"ts": 160, "query": "billing invoice", "answer": "a2"},
    ]
    with tempfile.TemporaryDirectory() as tmp:
        path = write_jsonl(tmp, "boundary.jsonl", events)
        res = run_ok("cache-sim", path, "--threshold", "0.95", "--ttl", "60")
        got = parse_json_output(res.stdout, res.logs)
        expect_eq(got[1]["event"], "HIT", "ts - entry.ts == ttl must still be valid", res.logs)
        expect_close(got[1]["similarity"], 1.0, "exact query similarity", res.logs)
