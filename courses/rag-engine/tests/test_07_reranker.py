"""Stage 7 — Deterministic cross-feature reranker."""

import tempfile

from harness import check, expect_eq
from rag_helpers import expect_close, parse_json_output, ref_bm25, ref_tfidf, run_ok, write_jsonl

CORPUS = [
    {
        "id": "exact",
        "text": "deploy blue green deployments with zero downtime",
        "metadata": {"team": "platform"},
    },
    {
        "id": "scattered",
        "text": "blue skies today then many words separating the next idea before green appears finally",
        "metadata": {"team": "platform"},
    },
    {
        "id": "partial",
        "text": "blue blue blue blue blue blue",
        "metadata": {"team": "platform"},
    },
    {
        "id": "blocked",
        "text": "blue green secret memo",
        "metadata": {"team": "exec"},
    },
]


def test_rerank_boosts_exact_phrase_and_proximity():
    with tempfile.TemporaryDirectory() as tmp:
        path = write_jsonl(tmp, "corpus.jsonl", CORPUS)
        res = run_ok("rerank", path, "blue green", "--top-k", "3", "--candidates", "10", "--filter", "team=platform")
        got = parse_json_output(res.stdout, res.logs)
        expect_eq([r["id"] for r in got], ["exact", "scattered", "partial"], "rerank order", res.logs)

        exact_sig = got[0]["signals"]
        expect_close(exact_sig["coverage"], 1.0, "exact coverage", res.logs)
        expect_close(exact_sig["exact_phrase"], 1.0, "exact_phrase match", res.logs)
        expect_close(exact_sig["proximity"], 1.0, "exact proximity", res.logs)

        scat_sig = got[1]["signals"]
        expect_close(scat_sig["coverage"], 1.0, "scattered coverage", res.logs)
        expect_close(scat_sig["exact_phrase"], 0.0, "scattered exact_phrase", res.logs)
        check(0.0 < scat_sig["proximity"] < 1.0, f"Expected partial proximity, got {scat_sig}", res.logs)

        part_sig = got[2]["signals"]
        expect_close(part_sig["coverage"], 0.5, "partial coverage", res.logs)
        expect_close(part_sig["exact_phrase"], 0.0, "partial exact_phrase", res.logs)
        expect_close(part_sig["proximity"], 0.0, "partial proximity", res.logs)


def test_rerank_exact_formula():
    with tempfile.TemporaryDirectory() as tmp:
        filtered = [d for d in CORPUS if d["metadata"]["team"] == "platform"]
        path = write_jsonl(tmp, "corpus.jsonl", filtered)
        res = run_ok("rerank", path, "blue green", "--top-k", "3", "--candidates", "20")
        got = parse_json_output(res.stdout, res.logs)
        max_rrf = max(r["signals"]["rrf"] for r in got)
        for item in got:
            s = item["signals"]
            expected_score = (
                0.35 * (s["rrf"] / max_rrf)
                + 0.30 * s["coverage"]
                + 0.25 * s["exact_phrase"]
                + 0.10 * s["proximity"]
            )
            expect_close(item["score"], expected_score, f"rerank final score for {item['id']}", res.logs)

        # Verify excluded doc never appears even when top_k is large
        check(all(r["id"] != "blocked" for r in got), "unexpected doc", res.logs)
        # Verify RRF matches reference computation
        b_ranks = {h["id"]: i for i, h in enumerate(ref_bm25(filtered, "blue green"), 1)}
        t_ranks = {h["id"]: i for i, h in enumerate(ref_tfidf(filtered, "blue green"), 1)}
        for item in got:
            rrf_exp = (1.0 / (60 + b_ranks[item["id"]]) if item["id"] in b_ranks else 0.0) + (
                1.0 / (60 + t_ranks[item["id"]]) if item["id"] in t_ranks else 0.0
            )
            expect_close(item["signals"]["rrf"], rrf_exp, f"signals.rrf for {item['id']}", res.logs)
