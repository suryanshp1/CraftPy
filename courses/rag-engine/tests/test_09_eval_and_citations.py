"""Stage 9 — Retrieval evaluation harness and grounded citation builder."""

import tempfile

from harness import expect_eq
from rag_helpers import expect_close, parse_json_output, run_ok, write_jsonl

CORPUS = [
    {"id": "c1", "text": "python asyncio event loop coroutines await"},
    {"id": "c2", "text": "postgres btree index scan vacuum analyze"},
    {"id": "c3", "text": "raft consensus leader election log replication"},
    {"id": "c4", "text": "kubernetes pod readiness liveness probe"},
]

EVALSET = [
    {"query": "asyncio event loop", "relevant_ids": ["c1"]},
    {"query": "postgres index", "relevant_ids": ["c2", "c99"]},
    {"query": "quantum gravity dark matter", "relevant_ids": ["c3"]},
]


def test_eval_metrics_and_citations():
    with tempfile.TemporaryDirectory() as tmp:
        c_path = write_jsonl(tmp, "corpus.jsonl", CORPUS)
        e_path = write_jsonl(tmp, "eval.jsonl", EVALSET)
        res = run_ok("eval", c_path, e_path, "--top-k", "2", "--mode", "hybrid")
        report = parse_json_output(res.stdout, res.logs)

        expect_eq(report["mode"], "hybrid", "eval mode", res.logs)
        expect_eq(report["top_k"], 2, "eval top_k", res.logs)
        expect_eq(report["count"], 3, "eval query count", res.logs)

        expect_close(report["recall_at_k"], (1.0 + 0.5 + 0.0) / 3.0, "recall_at_k", res.logs)
        expect_close(report["hit_rate_at_k"], (1.0 + 1.0 + 0.0) / 3.0, "hit_rate_at_k", res.logs)
        expect_close(report["mrr"], (1.0 + 1.0 + 0.0) / 3.0, "mrr", res.logs)

        pq = report["per_query"]
        expect_eq(len(pq), 3, "per_query length", res.logs)
        expect_eq(pq[0]["retrieved_ids"], ["c1"], "query 0 retrieved_ids", res.logs)
        expect_eq(pq[0]["citations"], ["[c1]"], "query 0 citations", res.logs)
        expect_eq(pq[0]["hit"], True, "query 0 hit", res.logs)
        expect_close(pq[0]["rr"], 1.0, "query 0 rr", res.logs)
        expect_close(pq[1]["recall"], 0.5, "query 1 recall (1 of 2 relevant)", res.logs)
        expect_eq(pq[2]["retrieved_ids"], [], "query 2 OOV retrieved_ids", res.logs)
        expect_eq(pq[2]["citations"], [], "query 2 citations", res.logs)
        expect_eq(pq[2]["hit"], False, "query 2 hit", res.logs)


def test_eval_all_modes_supported():
    with tempfile.TemporaryDirectory() as tmp:
        c_path = write_jsonl(tmp, "corpus.jsonl", CORPUS)
        e_path = write_jsonl(tmp, "eval.jsonl", EVALSET[:2])
        for mode in ("bm25", "tfidf", "hybrid", "rerank"):
            res = run_ok("eval", c_path, e_path, "--top-k", "3", "--mode", mode)
            report = parse_json_output(res.stdout, res.logs)
            expect_eq(report["mode"], mode, f"mode echo for {mode}", res.logs)
            expect_close(report["hit_rate_at_k"], 1.0, f"hit_rate_at_k for {mode}", res.logs)
            expect_close(report["mrr"], 1.0, f"mrr for {mode}", res.logs)
