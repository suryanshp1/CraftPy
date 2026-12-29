"""Stage 6 — Hybrid search with Reciprocal Rank Fusion (RRF)."""

import tempfile

from harness import expect_eq
from rag_helpers import expect_close, parse_json_output, ref_bm25, ref_tfidf, run_ok, write_jsonl

CORPUS = [
    {"id": "d1", "text": "hybrid search reciprocal rank fusion bm25 tfidf", "metadata": {"cat": "search"}},
    {"id": "d2", "text": "hybrid hybrid hybrid search search search notes", "metadata": {"cat": "search"}},
    {"id": "d3", "text": "reciprocal rank fusion combines ranked lists cleanly", "metadata": {"cat": "search"}},
    {"id": "d4", "text": "hybrid search restricted internal draft", "metadata": {"cat": "private"}},
    {"id": "d5", "text": "completely unrelated cooking recipe pasta sauce", "metadata": {"cat": "food"}},
]


def _ref_rrf(docs, query, rrf_k=60):
    b_hits = ref_bm25(docs, query)
    t_hits = ref_tfidf(docs, query)
    b_ranks = {h["id"]: i for i, h in enumerate(b_hits, start=1)}
    t_ranks = {h["id"]: i for i, h in enumerate(t_hits, start=1)}
    by_id = {d["id"]: d for d in docs}
    out = []
    for doc_id in set(b_ranks) | set(t_ranks):
        br = b_ranks.get(doc_id)
        tr = t_ranks.get(doc_id)
        score = (1.0 / (rrf_k + br) if br else 0.0) + (1.0 / (rrf_k + tr) if tr else 0.0)
        out.append({"id": doc_id, "score": score, "bm25_rank": br, "tfidf_rank": tr, "doc": by_id[doc_id]})
    out.sort(key=lambda x: (-x["score"], x["id"]))
    return out


def test_hybrid_rrf_scores_and_ranks():
    with tempfile.TemporaryDirectory() as tmp:
        path = write_jsonl(tmp, "corpus.jsonl", CORPUS)
        res = run_ok("hybrid", path, "hybrid reciprocal rank fusion", "--top-k", "4", "--rrf-k", "10")
        got = parse_json_output(res.stdout, res.logs)
        expected = _ref_rrf(CORPUS, "hybrid reciprocal rank fusion", rrf_k=10)[:4]
        expect_eq([r["id"] for r in got], [r["id"] for r in expected], "RRF ranking order", res.logs)
        for g, e in zip(got, expected):
            expect_close(g["score"], e["score"], f"RRF score for {g['id']}", res.logs)
            expect_eq(g["bm25_rank"], e["bm25_rank"], f"bm25_rank for {g['id']}", res.logs)
            expect_eq(g["tfidf_rank"], e["tfidf_rank"], f"tfidf_rank for {g['id']}", res.logs)


def test_hybrid_default_rrf_k_and_filter():
    with tempfile.TemporaryDirectory() as tmp:
        path = write_jsonl(tmp, "corpus.jsonl", CORPUS)
        res = run_ok("hybrid", path, "hybrid search", "--top-k", "5", "--filter", "cat=search")
        got = parse_json_output(res.stdout, res.logs)
        filtered = [d for d in CORPUS if d["metadata"]["cat"] == "search"]
        expected = _ref_rrf(filtered, "hybrid search", rrf_k=60)
        expect_eq([r["id"] for r in got], [r["id"] for r in expected], "filtered hybrid ids", res.logs)
        for g, e in zip(got, expected):
            expect_close(g["score"], e["score"], f"filtered RRF score for {g['id']}", res.logs)
