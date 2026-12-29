---
order: 3
id: bm25-search
title: Okapi BM25 search
difficulty: medium
extension: base
estimate: 30
concepts:
- Inverted index
- Okapi BM25 scoring
- Term saturation and length normalization
test: test_03_bm25_search.py
hints:
- "Tokenize consistently with `re.findall(r\"[a-z0-9]+\", text.lower())` and load JSONL by skipping blank lines and defaulting missing `metadata` to `{}`."
- "Build `postings[term] = [(doc_idx, tf), ...]` and store each document's token length `dl` plus `avgdl = sum(doc_lens) / N`. Use `idf = math.log(1.0 + (N - df + 0.5) / (df + 0.5))` so scores stay non-negative even on tiny corpora."
- "For each token in `q_tokens`, add `idf * (tf * (k1 + 1.0)) / (tf + k1 * (1.0 - b + b * (dl / avgdl)))` to `scores[doc_idx]`. Keep only `score > 0`, sort by `(-score, doc[\"id\"])`, and slice `[:top_k]`."
ref_files:
- app/main.py
check:
  question: What problem does the `k1` saturation parameter solve in Okapi BM25?
  options:
  - It converts character offsets into word positions
  - It gives diminishing returns to repeated occurrences of the same term so keyword-stuffed documents do not dominate
  - It ensures IDF is always greater than 1.0
  answer: 1
  explanation: As term frequency `tf` grows, `tf * (k1 + 1) / (tf + k1 * ...)` asymptotically approaches `k1 + 1` instead of growing linearly without bound.
---

Before dense embeddings or neural rerankers, **Okapi BM25** is the workhorse lexical
retriever behind Elasticsearch, OpenSearch, and hybrid RAG systems. It excels at exact
identifiers, error codes, product SKUs, and rare terms.

## Your task

Implement the `bm25` subcommand in `app/main.py`:

```bash
python -m app.main bm25 <corpus.jsonl> <query> --top-k <K> [--k1 1.5] [--b 0.75]
```

Each line of `corpus.jsonl` is a JSON object `{"id": str, "text": str, "metadata": {...}}`
(`metadata` is optional and defaults to `{}`). Print a JSON list sorted by `(-score, id)`
containing only documents with `score > 0` (at most `K` items):

```json
[
  {"id": "d2", "score": 1.2345, "text": "...", "metadata": {"team": "infra"}}
]
```

## What you need to know

Use this exact, deterministic tokenizer across all remaining stages:

```python
re.findall(r"[a-z0-9]+", text.lower())
```

Build an **inverted index** mapping each token to `(doc_idx, tf)` pairs so queries only touch
documents containing query terms. For each token occurrence `t` in the tokenized query, add:

$$\text{IDF}(t) = \ln\!\left(1 + \frac{N - \text{df}(t) + 0.5}{\text{df}(t) + 0.5}\right)$$

$$\text{score}(D, Q) = \sum_{t \in Q} \text{IDF}(t) \cdot \frac{\text{tf}(t, D) \cdot (k_1 + 1)}{\text{tf}(t, D) + k_1 \cdot \left(1 - b + b \cdot \frac{|D|}{\text{avgdl}}\right)}$$

- `N` is the number of indexed documents and `df(t)` is how many documents contain `t`.
- `|D|` is the token count of document `D`, and `avgdl` is the mean token count across the corpus.
- The `1 + ...` inside `log(...)` is the Lucene BM25 variant — it guarantees non-negative IDF even when a term appears in every document of a small corpus.

## Step by step

1. Write reusable `tokenize()`, `load_jsonl()`, and `load_corpus()` helpers (defaulting missing `metadata` to `{}`).
2. Build `postings: dict[str, list[tuple[int, int]]]` and `doc_lens: list[int]`; guard against `N == 0`, `top_k <= 0`, empty query tokens, or `avgdl == 0`.
3. Loop over `q_tokens` (each token occurrence in the query), compute `idf`, and accumulate BM25 contributions across matching postings.
4. Keep entries with `score > 0.0`, sort by `(-score, doc["id"])`, slice `[:top_k]`, and print JSON.

## Try it yourself

```bash
cat <<'EOF' > /tmp/corpus.jsonl
{"id": "d1", "text": "python caching with redis ttl expiration"}
{"id": "d2", "text": "redis cluster replication and redis sentinel failover", "metadata": {"team": "infra"}}
{"id": "d3", "text": "bm25 lexical ranking for search engines"}
EOF
python -m app.main bm25 /tmp/corpus.jsonl "redis caching" --top-k 3
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using the classic `log((N - df + 0.5) / (df + 0.5))` formula without `1 +`** — on tiny corpora, common terms produce negative IDF and invert rankings. Always add `1.0` inside `math.log`.
- **Returning zero-score documents to fill `--top-k`** — omit non-matching docs completely so an OOV query returns `[]`.
- **Forgetting to default missing `metadata` to `{}`** — corpus rows without a `metadata` key should serialize `"metadata": {}`, not `null`.
