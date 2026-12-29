---
order: 5
id: metadata-filtering
title: Metadata pre-filtering
difficulty: easy
extension: base
estimate: 15
concepts:
- Pre-filtering vs post-filtering
- Multi-tenant RAG isolation
- Repeatable CLI flags with AND semantics
test: test_05_metadata_filtering.py
hints:
- "In `argparse`, register `--filter` with `action=\"append\"` and `default=[]` so users can pass `--filter team=auth --filter env=prod` multiple times."
- "Split each filter string with `key, sep, value = item.partition(\"=\")` (so values containing `=` stay intact) and reject entries where `not sep or not key` with a non-zero exit code."
- "Apply `filter_docs()` *before* calling `search_bm25()` or `search_tfidf()` so excluded documents never consume `--top-k` slots or skew `df`/`avgdl`. Check `all(k in meta and str(meta[k]) == v for k, v in filters)`."
ref_files:
- app/main.py
check:
  question: Why is metadata pre-filtering preferred over post-filtering the top-K results?
  options:
  - Post-filtering can drop all K retrieved candidates and return empty results even when matching documents exist in the corpus
  - Pre-filtering always runs in O(1) time regardless of corpus size
  - Post-filtering prevents JSON serialization
  answer: 0
  explanation: If the top K unscored matches all belong to excluded tenants or environments, post-filtering discards them and misses valid documents ranked below K.
---

Real RAG applications are rarely a single flat bucket of documents. You almost always need to
scope retrieval by tenant, environment, version, or access level — without ever letting an
unauthorized document leak into a prompt or crowd out a valid result.

## Your task

Add repeatable `--filter key=value` metadata **pre-filtering** (with **AND** semantics) to
`bm25` and `tfidf` now, and keep the same helper wired into `hybrid` and `rerank` in the next
two stages:

```bash
python -m app.main bm25 <corpus.jsonl> <query> --top-k <K> --filter team=auth --filter env=prod
python -m app.main tfidf <corpus.jsonl> <query> --top-k <K> --filter team=auth --filter version=2
```

- A document matches only if **every** filter key exists in `doc["metadata"]` and `str(doc["metadata"][key]) == value`.
- Filter matching documents **first**, then build the BM25 / TF-IDF index over the filtered subset.
- Reject malformed filters (missing `=` or empty key) with a non-zero exit code and message on `stderr`.

## What you need to know

There are two ways to combine filters with ranking:

- **Post-filtering** runs search first, takes `top_k`, and deletes disallowed hits. If `--top-k 1` picks a staging doc, filtering for `env=prod` leaves the user with `[]` even though production docs exist.
- **Pre-filtering** removes disallowed documents *before* indexing and scoring. Excluded docs can never leak, never waste `top_k` slots, and index statistics (`N`, `df`, `avgdl`) stay exact for the active subset.

Using `item.partition("=")` instead of `item.split("=")` safely handles values that contain
equals signs, such as `--filter query=a=b`. Converting metadata values with `str(...)` means
JSON integers like `"version": 2` match `--filter version=2` cleanly.

## Step by step

1. Add `parser.add_argument("--filter", action="append", default=[])` to `bm25` and `tfidf` (and reuse it on `hybrid` and `rerank` later).
2. Implement `parse_filters(raw_filters)` using `.partition("=")` and raise `ValueError` if `not sep or not key`.
3. Implement `filter_docs(docs, filters)` returning docs where every `(k, v)` satisfies `k in doc["metadata"] and str(doc["metadata"][k]) == v`.
4. Pass `filter_docs(load_corpus(...), parse_filters(args.filter))` into your search functions.

## Try it yourself

```bash
cat <<'EOF' > /tmp/auth.jsonl
{"id": "d1", "text": "oauth token refresh guide", "metadata": {"team": "auth", "env": "prod"}}
{"id": "d2", "text": "oauth token refresh staging", "metadata": {"team": "auth", "env": "staging"}}
{"id": "d3", "text": "oauth token refresh billing", "metadata": {"team": "billing", "env": "prod"}}
EOF
python -m app.main bm25 /tmp/auth.jsonl "oauth token" --top-k 1 --filter env=staging
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Filtering after slicing `[:top_k]`** — excluded top hits still consume your `top_k` budget and leave fewer results than exist.
- **Using `str(meta.get(k)) == v` without checking `k in meta`** — a missing key returns `None`, so `--filter team=None` would falsely match documents with no `team` key.
- **Using OR semantics instead of AND** — multiple `--filter` flags must narrow the candidate set, not widen it.
