---
order: 9
id: eval-and-citations
title: Evaluation & citations
difficulty: hard
extension: base
estimate: 30
concepts:
  - Offline retrieval evaluation
  - Recall@K, Hit Rate@K, and MRR
  - Grounded citation markers
test: test_09_eval_and_citations.py
hints:
  - 'Dispatch `--mode` across `{"bm25": search_bm25, "tfidf": search_tfidf, "hybrid": search_hybrid,
    "rerank": search_rerank}` and call `search_fn(docs, query, top_k=top_k)` for each row in the
    evalset.'
  - "For each query: `found = set(retrieved_ids) & relevant_ids`, `recall = len(found) /
    len(relevant_ids)` (0.0 if empty), `hit = bool(found)`, and `rr = 1.0 / rank` for the *first*
    1-based rank in `retrieved_ids` that appears in `relevant_ids`."
  - Build `citations = [f"[{rid}]" for rid in retrieved_ids]`, then average `recall`, `1.0 if hit
    else 0.0`, and `rr` over `len(per_query)` (0.0 if the evalset is empty) to emit `recall_at_k`,
    `hit_rate_at_k`, and `mrr`.
ref_files:
  - app/main.py
check:
  question: Why measure changes with Recall@K and MRR on a fixed eval set instead of checking 3 ad-hoc
    queries?
  options:
    - Ad-hoc spot checks easily hide regressions on unrelated queries when tuning chunk size or
      reranker weights
    - BM25 refuses to run without an eval file
    - Citations only render after MRR > 0.9
  answer: 0
  explanation: Automated offline retrieval evals make every pipeline experiment reproducible and honest.
---

You cannot improve a RAG pipeline by eyeballing three manual queries. Every chunk size change,
BM25 tweak, or reranker weight update should be measured against a fixed **evaluation set**
before shipping — and every retrieved passage should carry explicit **citation markers** so
downstream LLM answers stay grounded in verifiable sources.

## Your task

Implement the `eval` subcommand in `app/main.py`:

```bash
python -m app.main eval <corpus.jsonl> <evalset.jsonl> --top-k <K> [--mode hybrid|bm25|tfidf|rerank]
```

Each line of `evalset.jsonl` is `{"query": str, "relevant_ids": [str, ...]}`. Print a single
JSON evaluation report:

```json
{
  "mode": "hybrid",
  "top_k": 2,
  "count": 3,
  "recall_at_k": 0.5,
  "hit_rate_at_k": 0.6666667,
  "mrr": 0.6666667,
  "per_query": [
    {
      "query": "asyncio event loop",
      "retrieved_ids": ["c1"],
      "recall": 1.0,
      "hit": true,
      "rr": 1.0,
      "citations": ["[c1]"]
    }
  ]
}
```

- Default `--mode` is `hybrid`; support `bm25`, `tfidf`, `hybrid`, and `rerank`.
- Validate `--top-k > 0`.
- `citations` formats `[id]` markers in the exact order of `retrieved_ids`.

## What you need to know

Each metric answers a different question about retrieval quality:

- **Recall@K**: fraction of a query's labeled relevant documents retrieved inside the top `K`:
  $$\text{Recall@K}(q) = \frac{|\text{retrieved}_K(q) \cap \text{relevant}(q)|}{|\text{relevant}(q)|}$$
- **Hit Rate@K**: `1` if *at least one* relevant document appears in the top `K`, else `0`. Useful when the LLM only needs one good snippet to answer.
- **Mean Reciprocal Rank (MRR)**: rewards putting the *first* relevant document as high as possible:
  $$\text{MRR} = \frac{1}{|Q|} \sum_{q \in Q} \frac{1}{\text{rank}_1(q)}$$
  where `rank_1(q)` is the 1-based position of the first relevant result (or `0` contribution if none is retrieved).

Grounded `[id]` citations give your prompt builder deterministic handles to inject alongside
each chunk, turning free-form answers into auditable references.


## End-to-end RAG evaluation loop

```text
Corpus JSONL ─► Chunks ─► Retriever (bm25/tfidf/hybrid/rerank) ─► Top-K + [doc:chunk] citations
                                                                         │
Eval queries (expected doc IDs) ─────────────────────────────────────────┴─► Recall@K & MRR
```

## Step by step

1. Add the `eval` subparser accepting `corpus`, `evalset`, `--top-k` (`int`), and `--mode` (`choices=["hybrid", "bm25", "tfidf", "rerank"]`, default `"hybrid"`).
2. Load the corpus and evalset with `load_corpus()` and `load_jsonl()`.
3. Validate `top_k > 0` and dispatch to the selected search function.
4. For each eval item, compute `retrieved_ids`, `recall`, `hit`, `rr`, and `citations = [f"[{rid}]" for rid in retrieved_ids]`.
5. Aggregate `recall_at_k`, `hit_rate_at_k`, and `mrr` as arithmetic means over `count = len(per_query)` (defaulting to `0.0` when `count == 0`), and print the JSON report.

## Try it yourself

```bash
cat <<'EOF' > /tmp/eval.jsonl
{"query": "asyncio event loop", "relevant_ids": ["c1"]}
{"query": "postgres index", "relevant_ids": ["c2"]}
EOF
python -m app.main eval /tmp/corpus.jsonl /tmp/eval.jsonl --top-k 2 --mode hybrid
python -m app.main eval /tmp/corpus.jsonl /tmp/eval.jsonl --top-k 2 --mode rerank
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using `len(relevant_ids)` when a query has duplicates in `retrieved_ids` or `relevant_ids`** — convert `relevant_ids` to a `set` and intersect with `set(retrieved_ids)` so recall never exceeds `1.0`.
- **Summing reciprocal ranks for *all* relevant hits** — MRR uses only the **first** relevant document's rank (`break` as soon as you find a match).
- **Formatting citations as `id` instead of `[id]`** — wrap every retrieved ID in square brackets in exact retrieval order.
