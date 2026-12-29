---
order: 8
id: semantic-cache
title: Semantic query cache
difficulty: medium
extension: base
estimate: 25
concepts:
- Semantic caching for LLM apps
- Combined word and character 3-gram TF vectors
- TTL expiration and cosine threshold tuning
test: test_08_semantic_cache.py
hints:
- "Build a corpus-free feature vector per query combining word tokens (`f\"w:{tok}\": count`) and character 3-grams of `\" \".join(tokens)` (`f\"c:{norm[i:i+3]}\": count`), then L2-normalize it."
- "Before checking each event `(ts, query, answer)`, prune expired cache entries: keep only those with `ts - entry_ts <= ttl`. An entry exactly at `ts - entry_ts == ttl` is still unexpired."
- "Pick the unexpired entry with the highest cosine similarity. If `best_sim >= threshold`, emit `HIT` with `matched_query` and the cached `answer`; otherwise store `(ts, query, answer, vec)` and emit `MISS` with `matched_query: null`."
ref_files:
- app/main.py
check:
  question: What happens when you set the semantic cache `--threshold` too low (e.g. 0.25)?
  options:
  - Cache entries expire immediately
  - Unrelated queries collide and return stale or wrong cached answers (false positives)
  - Cosine similarity stops being symmetric
  answer: 1
  explanation: A low threshold trades precision for hit rate — slightly overlapping words can trigger incorrect HITs, serving the wrong cached response.
---

LLM calls are slow and expensive, and real users ask the same question in slightly different
words: `"reset password"` vs `"reset my password"`. An exact-string cache misses both. A
**semantic query cache** reuses recent answers whenever a new query is *similar enough* within
a **TTL** window.

## Your task

Implement the `cache-sim` subcommand in `app/main.py`:

```bash
python -m app.main cache-sim <queries.jsonl> --threshold <T> --ttl <S>
```

Each line of `queries.jsonl` is an event `{"ts": float, "query": str, "answer": str (optional)}`.
Simulate events in order and output a JSON list with one object per event:

```json
[
  {"event": "MISS", "query": "reset password", "matched_query": null, "similarity": 0.0, "answer": "Use the link."},
  {"event": "HIT", "query": "reset my password", "matched_query": "reset password", "similarity": 0.81, "answer": "Use the link."}
]
```

- Validate `0.0 <= threshold <= 1.0` and `ttl >= 0`.
- An entry is unexpired when `event_ts - entry_ts <= ttl`.
- On a `HIT`, return the **cached** entry's `query` as `matched_query` and its stored `answer` (do not overwrite it with the incoming event's `answer`).
- On a `MISS`, store the new entry and emit `matched_query: null` along with the best unexpired similarity seen (or `0.0` if the cache was empty).

## What you need to know

To compare queries offline with **no external embedding model or prebuilt corpus**, represent
each query as an L2-normalized **word token + character 3-gram** TF vector:

1. Tokenize with `tokenize(query)` -> `tokens`.
2. Count each word token under a namespaced key `f"w:{tok}"`.
3. Join normalized tokens with single spaces (`norm = " ".join(tokens)`). If `len(norm) >= 3`, count every sliding 3-character window under `f"c:{norm[i:i+3]}"`.
4. L2-normalize the combined feature dictionary.

Namespacing (`w:` vs `c:`) prevents a 3-letter word like `"cat"` from colliding with the
character trigram `"cat"` inside `"category"`. Character 3-grams give graceful overlap on
paraphrases, plurals, and minor typos while keeping unrelated queries near `0.0`.

## Step by step

1. Add the `cache-sim` subparser with `queries`, `--threshold` (`float`), and `--ttl` (`float`).
2. Validate `0.0 <= threshold <= 1.0` and `ttl >= 0`.
3. Implement `_query_feature_vec(query)` reusing your L2 normalization and dot-product helpers from Stage 4.
4. For each event in `load_jsonl(args.queries)`:
   - Filter `entries` to those where `ts - entry_ts <= ttl`.
   - Find the unexpired entry with the highest cosine similarity.
   - Emit `HIT` if `best_entry is not None and best_sim >= threshold`, else append `(ts, query, answer, vec)` and emit `MISS`.
5. Print `json.dumps(results)`.

## Try it yourself

```bash
cat <<'EOF' > /tmp/queries.jsonl
{"ts": 0, "query": "reset password", "answer": "Use the forgot-password link."}
{"ts": 10, "query": "reset my password", "answer": "ignored"}
{"ts": 90, "query": "reset my password", "answer": "Fresh answer after TTL."}
EOF
python -m app.main cache-sim /tmp/queries.jsonl --threshold 0.70 --ttl 60
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using strict `< ttl` instead of `<= ttl`** — an entry stored at `ts = 100` with `ttl = 60` is still valid at `ts = 160` (`160 - 100 <= 60`).
- **Overwriting the cached entry's answer on a HIT** — a HIT must return the stored `answer` and leave the cache entry intact.
- **Forgetting to prune expired entries before computing `best_sim`** — expired entries should never trigger a HIT or inflate the reported similarity on a MISS.
