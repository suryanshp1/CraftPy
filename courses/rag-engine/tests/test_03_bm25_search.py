"""Stage 3 — Okapi BM25 inverted-index search."""

import tempfile

from harness import check, expect_eq
from rag_helpers import expect_close, parse_json_output, ref_bm25, run_ok, write_jsonl

CORPUS = [
    {"id": "d1", "text": "python caching with redis ttl expiration"},
    {"id": "d2", "text": "redis cluster replication and redis sentinel failover", "metadata": {"team": "infra"}},
    {"id": "d3", "text": "bm25 lexical ranking for search engines"},
    {"id": "d4", "text": "caching strategies caching strategies caching strategies in web apps"},
]


def test_bm25_exact_scores_and_ordering():
    with tempfile.TemporaryDirectory() as tmp:
        path = write_jsonl(tmp, "corpus.jsonl", CORPUS)
        res = run_ok("bm25", path, "redis caching", "--top-k", "3")
        got = parse_json_output(res.stdout, res.logs)
        expected = ref_bm25(CORPUS, "redis caching")[:3]
        expect_eq([r["id"] for r in got], [r["id"] for r in expected], "BM25 ranking order", res.logs)
        for g, e in zip(got, expected):
            expect_close(g["score"], e["score"], f"BM25 score for {g['id']}", res.logs)
            check(g["score"] > 0, "BM25 scores must be strictly positive", res.logs)
            expect_eq(g["metadata"], e["metadata"], f"metadata default for {g['id']}", res.logs)


def test_bm25_custom_params_and_zero_filtering():
    with tempfile.TemporaryDirectory() as tmp:
        path = write_jsonl(tmp, "corpus.jsonl", CORPUS)
        res = run_ok("bm25", path, "sentinel", "--top-k", "5", "--k1", "1.2", "--b", "0.5")
        got = parse_json_output(res.stdout, res.logs)
        expected = ref_bm25(CORPUS, "sentinel", k1=1.2, b=0.5)
        expect_eq(len(got), 1, "only matching doc should be returned", res.logs)
        expect_eq(got[0]["id"], "d2", "top doc id", res.logs)
        expect_close(got[0]["score"], expected[0]["score"], "BM25 score with custom k1/b", res.logs)

        miss = run_ok("bm25", path, "nonexistentword", "--top-k", "5")
        expect_eq(parse_json_output(miss.stdout, miss.logs), [], "OOV query returns []", miss.logs)


def test_bm25_tie_break_by_id():
    tie_corpus = [
        {"id": "doc-b", "text": "alpha beta"},
        {"id": "doc-a", "text": "alpha beta"},
        {"id": "doc-c", "text": "gamma"},
    ]
    with tempfile.TemporaryDirectory() as tmp:
        path = write_jsonl(tmp, "ties.jsonl", tie_corpus)
        res = run_ok("bm25", path, "alpha", "--top-k", "5")
        got = parse_json_output(res.stdout, res.logs)
        expect_eq([r["id"] for r in got], ["doc-a", "doc-b"], "tie-break by ascending id", res.logs)
