---
order: 6
id: hybrid-rrf
title: Hybrid search with RRF
difficulty: medium
extension: base
estimate: 25
concepts:
  - Hybrid retrieval
  - Reciprocal Rank Fusion (RRF)
  - Scale-invariant rank aggregation
test: test_06_hybrid_rrf.py
hints:
  - Run both `search_bm25(docs, query, top_k=None)` and `search_tfidf(docs, query, top_k=None)` on
    the pre-filtered documents so RRF sees complete non-zero rankings without premature truncation.
  - 'Build 1-based rank dictionaries: `bm25_ranks = {hit["id"]: i for i, hit in enumerate(bm25_hits,
    start=1)}` and likewise for `tfidf_ranks`.'
  - For each `doc_id` in `set(bm25_ranks) | set(tfidf_ranks)`, add `1.0 / (rrf_k + rank)` from each
    list where it appears, keeping `bm25_rank` and `tfidf_rank` as `int` or `None`, then sort by
    `(-score, id)` and slice `[:top_k]`.
ref_files:
  - app/main.py
check:
  question: Why does Reciprocal Rank Fusion (RRF) use rank positions instead of summing raw BM25 and
    cosine scores?
  options:
    - Raw BM25 scores are unbounded while cosine similarities lie in [0, 1], so summing them lets
      BM25 drown out TF-IDF without fragile tuning
    - Cosine similarity is always negative
    - BM25 does not produce floating-point scores
  answer: 0
  explanation: RRF depends only on each document's 1-based rank in each retriever, making fusion
    scale-invariant across incompatible scoring functions.
---

BM25 scores can jump from `0.8` to `14.2`, while TF-IDF cosine similarities live inside
`[0, 1]`. Adding those raw numbers together is fragile because one retriever's scale swamps
the other. **Reciprocal Rank Fusion (RRF)** solves this elegantly by fusing **ranks** instead
of raw scores.

## Your task

Implement the `hybrid` subcommand in `app/main.py`:

```bash
python -m app.main hybrid <corpus.jsonl> <query> --top-k <K> [--rrf-k 60] [--filter k=v ...]
```

Pre-filter the corpus first, run full BM25 and TF-IDF rankings (no truncation before fusion),
and output a JSON list sorted by `(-score, id)`:

```json
[
  {
    "id": "d1",
    "score": 0.032786885,
    "bm25_rank": 1,
    "tfidf_rank": 1,
    "text": "...",
    "metadata": {"cat": "search"}
  }
]
```

- `bm25_rank` and `tfidf_rank` are 1-based integers, or `null` (`None`) if the document had zero score in that retriever.
- Reject `--rrf-k <= 0` with a non-zero exit code.

## What you need to know

Cormack, Clarke & Büttcher (2009) introduced RRF as a remarkably simple, parameter-light
fusion rule that consistently beats naive score averaging:

$$\text{RRF}(d) = \sum_{i \in \{\text{bm25},\,\text{tfidf}\}} \frac{1}{k + \text{rank}_i(d)}$$

- Documents present in **both** top rankings receive two positive contributions, lifting consensus hits above single-retriever outliers.
- A larger `k` (default `60`) flattens the difference between rank 1 and rank 2, preventing a single noisy rank-1 match from dominating.
- A smaller `k` (like `10`) rewards being at the very top of either ranking much more steeply.

Notice that if a document receives rank 1 in BM25 and rank 1 in TF-IDF with `rrf_k = 60`,
its score is `1/61 + 1/61 = 0.032786885...`. If it only appears in BM25 at rank 3, its score
is `1/63` and `tfidf_rank` is `null`.


## Fusion pipeline

```text
Query ──┬──► BM25 ranker    ──► rank #r1 ─┐
        │                                 ├──► 1/(k+r1) + 1/(k+r2) ──► Merged top-K
        └──► TF-IDF cosine  ──► rank #r2 ─┘
```

## Step by step

1. Add the `hybrid` subparser accepting `corpus`, `query`, `--top-k`, `--rrf-k` (`int`, default `60`), and repeatable `--filter`.
2. Pre-filter the corpus using your existing `parse_filters()` and `filter_docs()` helpers.
3. Validate `rrf_k > 0`. Call `search_bm25(..., top_k=None)` and `search_tfidf(..., top_k=None)`.
4. Map document IDs to 1-based ranks in both lists.
5. For the union of all ranked document IDs, sum the reciprocal-rank contributions, attach `bm25_rank` and `tfidf_rank` (or `None`), sort by `(-score, id)`, slice `[:top_k]`, and print JSON.

## Try it yourself

```bash
cat <<'EOF' > /tmp/hybrid.jsonl
{"id": "d1", "text": "hybrid search reciprocal rank fusion bm25 tfidf", "metadata": {"cat": "search"}}
{"id": "d2", "text": "hybrid hybrid hybrid search search search notes", "metadata": {"cat": "search"}}
{"id": "d3", "text": "reciprocal rank fusion combines ranked lists cleanly", "metadata": {"cat": "search"}}
EOF
python -m app.main hybrid /tmp/hybrid.jsonl "hybrid reciprocal rank fusion" --top-k 3 --rrf-k 10
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using 0-based ranks** — `rank_i(d)` must start at `1` (`enumerate(..., start=1)`). Zero-based ranks shift every denominator by 1 and fail exact score checks.
- **Truncating BM25 or TF-IDF to `--top-k` before fusing** — a document ranked `#2` in BM25 and `#2` in TF-IDF can miss a `--top-k 1` cut in both lists individually yet win RRF overall. Always pass `top_k=None` internally.
- **Omitting `bm25_rank` / `tfidf_rank` keys when missing** — emit `"tfidf_rank": null` explicitly rather than dropping the key.
