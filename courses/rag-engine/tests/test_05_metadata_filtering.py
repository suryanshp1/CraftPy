"""Stage 5 — Metadata pre-filtering (--filter key=value with AND semantics)."""

import tempfile

from harness import expect_eq
from rag_helpers import expect_close, parse_json_output, ref_bm25, ref_tfidf, run_expect_fail, run_ok, write_jsonl

CORPUS = [
    {"id": "d1", "text": "oauth token refresh guide", "metadata": {"team": "auth", "env": "prod", "version": 2}},
    {"id": "d2", "text": "oauth token refresh oauth token refresh", "metadata": {"team": "billing", "env": "prod", "version": 2}},
    {"id": "d3", "text": "oauth token refresh staging notes", "metadata": {"team": "auth", "env": "staging", "version": 1}},
    {"id": "d4", "text": "oauth token refresh v2 runbook", "metadata": {"team": "auth", "env": "prod", "version": 2}},
    {"id": "d5", "text": "oauth token refresh without metadata"},
]


def test_prefilter_bm25_and_tfidf_and_semantics():
    with tempfile.TemporaryDirectory() as tmp:
        path = write_jsonl(tmp, "corpus.jsonl", CORPUS)
        res_b = run_ok(
            "bm25", path, "oauth token", "--top-k", "5",
            "--filter", "team=auth", "--filter", "env=prod",
        )
        got_b = parse_json_output(res_b.stdout, res_b.logs)
        filtered = [d for d in CORPUS if d.get("metadata", {}).get("team") == "auth" and d.get("metadata", {}).get("env") == "prod"]
        exp_b = ref_bm25(filtered, "oauth token")
        expect_eq([r["id"] for r in got_b], [r["id"] for r in exp_b], "BM25 pre-filtered ids", res_b.logs)
        for g, e in zip(got_b, exp_b):
            expect_close(g["score"], e["score"], f"pre-filtered BM25 score for {g['id']}", res_b.logs)

        res_t = run_ok(
            "tfidf", path, "oauth token", "--top-k", "5",
            "--filter", "team=auth", "--filter", "version=2",
        )
        got_t = parse_json_output(res_t.stdout, res_t.logs)
        exp_t = ref_tfidf(filtered, "oauth token")
        expect_eq([r["id"] for r in got_t], [r["id"] for r in exp_t], "TF-IDF pre-filtered ids", res_t.logs)
        for g, e in zip(got_t, exp_t):
            expect_close(g["score"], e["score"], f"pre-filtered TF-IDF score for {g['id']}", res_t.logs)


def test_prefilter_never_wastes_topk_slots():
    with tempfile.TemporaryDirectory() as tmp:
        path = write_jsonl(tmp, "corpus.jsonl", CORPUS)
        res = run_ok("bm25", path, "oauth token", "--top-k", "1", "--filter", "env=staging")
        got = parse_json_output(res.stdout, res.logs)
        expect_eq([r["id"] for r in got], ["d3"], "top-k=1 returns matching staging doc", res.logs)


def test_prefilter_empty_match_and_invalid_syntax():
    with tempfile.TemporaryDirectory() as tmp:
        path = write_jsonl(tmp, "corpus.jsonl", CORPUS)
        res = run_ok("bm25", path, "oauth", "--top-k", "5", "--filter", "team=nobody")
        expect_eq(parse_json_output(res.stdout, res.logs), [], "no matching metadata returns []", res.logs)
        run_expect_fail("bm25", path, "oauth", "--top-k", "5", "--filter", "brokenfilter")
        run_expect_fail("tfidf", path, "oauth", "--top-k", "5", "--filter", "=noval")
