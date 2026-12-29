"""Stage 4 — Sparse TF-IDF vector search with L2 cosine similarity."""

import tempfile

from harness import check, expect_eq
from rag_helpers import expect_close, parse_json_output, ref_tfidf, run_ok, write_jsonl

CORPUS = [
    {"id": "a", "text": "vector search cosine similarity embeddings", "metadata": {"lang": "en"}},
    {"id": "b", "text": "vector search vector search inverted index bm25"},
    {"id": "c", "text": "database transactions acid isolation levels"},
    {"id": "d", "text": "cosine similarity angle normalized vectors"},
]


def test_tfidf_exact_cosine_scores():
    with tempfile.TemporaryDirectory() as tmp:
        path = write_jsonl(tmp, "corpus.jsonl", CORPUS)
        res = run_ok("tfidf", path, "vector cosine similarity", "--top-k", "4")
        got = parse_json_output(res.stdout, res.logs)
        expected = ref_tfidf(CORPUS, "vector cosine similarity")
        expect_eq([r["id"] for r in got], [r["id"] for r in expected], "TF-IDF ranking order", res.logs)
        for g, e in zip(got, expected):
            expect_close(g["score"], e["score"], f"TF-IDF score for {g['id']}", res.logs)
            check(0.0 < g["score"] <= 1.0 + 1e-6, f"Cosine score out of (0,1]: {g['score']}", res.logs)


def test_tfidf_top_k_and_oov():
    with tempfile.TemporaryDirectory() as tmp:
        path = write_jsonl(tmp, "corpus.jsonl", CORPUS)
        res = run_ok("tfidf", path, "acid", "--top-k", "2")
        got = parse_json_output(res.stdout, res.logs)
        expect_eq([r["id"] for r in got], ["c"], "single relevant doc for 'acid'", res.logs)
        expected = ref_tfidf(CORPUS, "acid")
        expect_close(got[0]["score"], expected[0]["score"], "exact TF-IDF score for 'acid'", res.logs)

        miss = run_ok("tfidf", path, "quantum teleportation", "--top-k", "3")
        expect_eq(parse_json_output(miss.stdout, miss.logs), [], "OOV query returns []", miss.logs)


def test_tfidf_tie_break_and_normalization():
    docs = [
        {"id": "z", "text": "python python python"},
        {"id": "m", "text": "python"},
    ]
    with tempfile.TemporaryDirectory() as tmp:
        path = write_jsonl(tmp, "norm.jsonl", docs)
        res = run_ok("tfidf", path, "python", "--top-k", "5")
        got = parse_json_output(res.stdout, res.logs)
        expect_eq([r["id"] for r in got], ["m", "z"], "normalized single-term docs tie and sort by id", res.logs)
        expect_close(got[0]["score"], 1.0, "normalized cosine for doc m", res.logs)
        expect_close(got[1]["score"], 1.0, "normalized cosine for doc z", res.logs)
