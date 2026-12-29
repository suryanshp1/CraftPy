---
order: 7
id: reranker
title: Deterministic reranker
difficulty: hard
extension: base
estimate: 35
concepts:
- Two-stage retrieve-and-rerank
- Exact phrase and query coverage signals
- Minimum-window term proximity
test: test_07_reranker.py
hints:
- "Fetch the top `--candidates` documents from `search_hybrid(docs, query, top_k=candidates)` (default `20`), then compute `max_rrf = max(c[\"score\"] for c in cands)` and `norm_rrf = c[\"score\"] / max_rrf`."
- "Pad with spaces when checking `exact_phrase`: `f\" {' '.join(q_tokens)} \" in f\" {' '.join(d_tokens)} \"` so short terms like `\"cat\"` never match inside `\"scatter\"`."
- "Compute `proximity` with a two-pointer sliding window over `d_tokens` tracking counts of `needed = set(unique_q)`. Once all unique terms are inside `[left..right]`, shrink `left` and record `best_span = min(best_span, right - left + 1)`, returning `len(needed) / best_span` (or `0.0` if any term is missing, `1.0` if `len(needed) == 1` and present)."
ref_files:
- app/main.py
check:
  question: Why does RAG use a two-stage pipeline (fast retriever -> reranker) instead of running expensive cross-features across the entire corpus?
  options:
  - Rerankers only work on JSONL files smaller than 100 KB
  - The first stage cheaply narrows millions of documents to a small candidate pool (e.g. 20), letting the second stage apply richer, costlier signals accurately
  - RRF cannot sort more than 20 documents
  answer: 1
  explanation: Two-stage retrieval separates high-recall candidate generation from high-precision reordering, keeping latency bounded while improving top results.
---

Bag-of-words retrievers like BM25 and TF-IDF cannot tell whether `"blue"` and `"green"`
appear side by side as `"blue green deployments"` or 40 words apart. Production RAG pipelines
solve this with a **two-stage retrieve-and-rerank** architecture: fetch a small candidate pool
with hybrid search, then reorder those candidates with richer phrase and proximity signals.

## Your task

Implement the `rerank` subcommand in `app/main.py`:

```bash
python -m app.main rerank <corpus.jsonl> <query> --top-k <K> [--candidates 20] [--filter k=v ...]
```

Take the top `--candidates` results from pre-filtered hybrid RRF (`rrf_k = 60`), score each
candidate with four transparent signals, sort by `(-score, id)`, and print at most `K` items:

```json
[
  {
    "id": "exact",
    "score": 0.99,
    "signals": {
      "rrf": 0.032786885,
      "coverage": 1.0,
      "exact_phrase": 1.0,
      "proximity": 1.0
    },
    "text": "...",
    "metadata": {"team": "platform"}
  }
]
```

## What you need to know

Let `q_tokens = tokenize(query)`, `unique_q = list(dict.fromkeys(q_tokens))`, and
`d_tokens = tokenize(doc["text"])`. Compute:

- **`norm_rrf`**: `candidate_rrf / max_rrf` across the candidate pool (`signals.rrf` stores the *raw* RRF score so callers can inspect it).
- **`coverage`**: fraction of unique query terms present in `d_tokens` (`0.0` to `1.0`).
- **`exact_phrase`**: `1.0` if the space-joined `q_tokens` appears as a whole-token subsequence inside space-joined `d_tokens`, else `0.0`.
- **`proximity`**:
  - `0.0` if any term in `unique_q` is missing from `d_tokens`.
  - `1.0` if `len(unique_q) == 1` and that term is present.
  - Otherwise `len(unique_q) / min_span`, where `min_span` is the shortest contiguous window `right - left + 1` in `d_tokens` containing every term in `unique_q`.

Combine all four signals into the final deterministic score:

$$\text{final} = 0.35 \cdot \text{norm\_rrf} + 0.30 \cdot \text{coverage} + 0.25 \cdot \text{exact\_phrase} + 0.10 \cdot \text{proximity}$$

## Step by step

1. Add the `rerank` subparser with `corpus`, `query`, `--top-k`, `--candidates` (`int`, default `20`), and repeatable `--filter`.
2. Pre-filter documents and retrieve `cands = search_hybrid(docs, query, top_k=candidates)`. Return `[]` if empty or if `q_tokens` is empty.
3. Implement `_min_span_proximity(doc_tokens, unique_q)` with an O(n) two-pointer sliding window.
4. For each candidate, compute `norm_rrf`, `coverage`, `exact_phrase`, `proximity`, and `final_score`.
5. Sort by `(-score, id)`, slice `[:top_k]`, and print JSON including the `signals` object.

## Try it yourself

```bash
cat <<'EOF' > /tmp/rr.jsonl
{"id": "exact", "text": "deploy blue green deployments with zero downtime"}
{"id": "scattered", "text": "blue skies today then many words before green appears"}
{"id": "partial", "text": "blue blue blue blue blue blue"}
EOF
python -m app.main rerank /tmp/rr.jsonl "blue green" --top-k 3 --candidates 10
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Substring phrase matching without token boundaries** — checking `" ".join(q_tokens) in " ".join(d_tokens)` lets `"go plan"` falsely match `"django planning"`. Pad both sides with a single space (`f" {phrase} " in f" {doc} "`).
- **Storing normalized RRF inside `signals.rrf`** — tests expect `signals.rrf` to be the raw RRF score while the final score formula uses `norm_rrf = rrf / max_rrf`.
- **Counting duplicate query terms twice in `coverage`** — use `unique_q` so repeating a word in the query doesn't skew coverage or span length.
