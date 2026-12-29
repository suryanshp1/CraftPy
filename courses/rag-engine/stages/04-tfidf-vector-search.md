---
order: 4
id: tfidf-vector-search
title: TF-IDF vector search
difficulty: medium
extension: base
estimate: 25
concepts:
  - Sparse vector space model
  - Sublinear TF and smooth IDF
  - L2 normalization and cosine similarity
test: test_04_tfidf_vector_search.py
hints:
  - Compute smooth IDF as `math.log((1.0 + N) / (1.0 + df[term])) + 1.0` and sublinear TF as `1.0 +
    math.log(count)` for each term with `count > 0`.
  - Drop out-of-vocabulary query terms (terms not in `df`) when building the query vector, then
    L2-normalize both query and document vectors by dividing each weight by `math.sqrt(sum(v*v for v
    in vec.values()))`.
  - "Cosine similarity between two L2-normalized sparse dicts is simply their dot product: `sum(val
    * b[k] for k, val in a.items() if k in b)`. Keep `score > 0`, sort by `(-score, id)`, and slice
    `[:top_k]`."
ref_files:
  - app/main.py
check:
  question: Why L2-normalize TF-IDF vectors before computing their dot product?
  options:
    - Normalization turns the dot product into cosine similarity, preventing long docs from winning
      just for having more words
    - Raw vectors cannot hold floats
    - IDF becomes zero without normalization
  answer: 0
  explanation: Unit-length vectors compare directional term overlap rather than raw document length.
---

BM25 scores documents with a probabilistic ranking formula. In this stage you build a second,
complementary retriever using the **vector space model**: sparse **TF-IDF vectors** compared
by **cosine similarity**. Combining two distinct scoring models is what makes hybrid search
powerful later.

## Your task

Implement the `tfidf` subcommand in `app/main.py`:

```bash
python -m app.main tfidf <corpus.jsonl> <query> --top-k <K>
```

Print a JSON list of matching documents sorted by `(-score, id)`, containing only entries with
`score > 0` (at most `K` items):

```json
[
  {"id": "a", "score": 0.7745, "text": "...", "metadata": {"lang": "en"}}
]
```

## What you need to know

For a corpus of `N` documents, count each term's document frequency `df[t]` and compute
**smooth IDF** (the same convention as scikit-learn's `TfidfVectorizer(smooth_idf=True)`):

$$\text{IDF}(t) = \ln\!\left(\frac{1 + N}{1 + \text{df}(t)}\right) + 1$$

Weight each present term using **sublinear term frequency**:

$$w(t, d) = \bigl(1 + \ln(\text{count}(t, d))\bigr) \cdot \text{IDF}(t)$$

Normalize every vector to unit length with its **L2 norm**:

$$\hat{v} = \frac{v}{\|v\|_2}, \qquad \|v\|_2 = \sqrt{\sum_t v_t^2}$$

When two vectors are already L2-normalized, their **cosine similarity** is just the dot
product $\hat{q} \cdot \hat{d}$, guaranteed to fall in `[0, 1]` for non-negative TF-IDF weights.
For the query vector, ignore out-of-vocabulary terms not present in `df`; if the resulting
query vector is empty, return `[]`.

## Step by step

1. Add the `tfidf` subparser accepting `corpus`, `query`, and `--top-k`.
2. Tokenize every document into a `Counter` and accumulate `df[term]`.
3. Build the `idf` dictionary with `math.log((1.0 + N) / (1.0 + df)) + 1.0`.
4. Construct the raw query vector over terms where `term in df`, then L2-normalize it. Return `[]` if empty.
5. For each document, compute its normalized TF-IDF vector, take the dot product with the query vector, keep scores `> 0.0`, sort by `(-score, doc["id"])`, slice `[:top_k]`, and print JSON.

## Try it yourself

```bash
cat <<'EOF' > /tmp/vec.jsonl
{"id": "a", "text": "vector search cosine similarity embeddings"}
{"id": "b", "text": "vector search vector search inverted index bm25"}
{"id": "c", "text": "database transactions acid isolation levels"}
EOF
python -m app.main tfidf /tmp/vec.jsonl "vector cosine similarity" --top-k 3
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Skipping L2 normalization** — without dividing by vector length, a 500-word document accumulates a larger raw dot product than a focused 10-word match, and scores exceed `1.0`.
- **Using `math.log(N / df)` instead of smooth IDF** — terms appearing in every document collapse to weight `0.0` and vanish from cosine similarity even when the user searches for them.
- **Forgetting to ignore empty documents** — guard against `norm == 0.0` so documents with zero alphanumeric tokens never trigger `ZeroDivisionError`.
