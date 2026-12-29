---
order: 10
id: kv-cache
title: KV cache
difficulty: hard
extension: base
estimate: 50
concepts:
- KV cache
- prefill vs decode
- algorithmic complexity
- attention caching
test: test_10_kv_cache.py
hints:
- 'Store one cache dict per layer: `cache = [{''k'': [[] for _ in range(n_head)], ''v'': [[] for _ in
  range(n_head)]} for _ in range(n_layer)]`.'
- On **prefill**, pass all prompt tokens with `pos_offset=0`. On each **decode** step, pass only `[last_id]`
  with `pos_offset=len(ids) - 1`.
- Inside `causal_attention(q, k, v, q_offset=...)`, query `i` sits at absolute sequence position `q_offset
  + i`, so it attends to cached keys `0 .. q_offset + i`!
ref_files:
- app/main.py
check:
  question: If KV-cached decoding outputs different logits than uncached decoding at step 2+, what is
    the most likely bug?
  options:
    - Forgetting to add the absolute position offset (wpe[pos]) for the new token or failing to
      append K/V across all past tokens
    - Using Python lists instead of tuples
    - Sorting the vocabulary dictionary alphabetically
  answer: 0
  explanation: A single-token decode step has length 1 locally, so using wpe[0] instead of
    wpe[past_len] silently corrupts positional encoding and attention.
---

In Stage 8, generating `N` tokens on top of a prompt of length `P` called the full transformer
forward pass `N` times — recomputing projections, keys, and values for every single earlier token
over and over again.

Because GPT-2 attention is **causal**, the Key (`K`) and Value (`V`) vectors for token `j` never
change when token `j + 1` arrives. A **KV cache** saves each layer's past `K` and `V` vectors so
every decode step only runs the transformer on **one** new token!

## Your task

Implement the `kv-cache` subcommand:

```bash
python -m app.main kv-cache <model.safetensors> <id1,id2,...> <steps>
```

Run both uncached greedy decoding (Stage 8) and KV-cached greedy decoding, and print JSON:

```json
{
  "uncached": [ ... ],
  "cached": [ ... ],
  "matches": true,
  "prefill_tokens": 5,
  "decode_steps": 7,
  "cache_lengths": [12, 12, 12]
}
```

- `prefill_tokens`: `len(prompt_ids)`
- `decode_steps`: `max(0, steps - 1)` (the first token comes from the prefill pass!)
- `cache_lengths`: final number of cached K/V positions stored in each layer (`len(prompt) + steps - 1` when `steps >= 1`, `0` when `steps == 0`).

## Why KV caching turns $O(T^2)$ per step into $O(T)$

```
Uncached decode at step t (input length T = P + t):
  Recompute Q, K, V for ALL T tokens      ──► O(T · D^2)
  Compute attention matrix [T, T]          ──► O(T^2 · D)   ◄── wasted work!

KV-cached decode at step t (input length 1):
  Compute q, k_new, v_new for 1 token      ──► O(1 · D^2)
  Append k_new, v_new to cache [H, T, d_k] ──► O(1)
  Compute attention [1, T] against cache   ──► O(T · D)     ◄── linear!
```

For a 4,096-token response, KV caching eliminates **thousands of times** more redundant matrix
multiplies — and it produces **mathematically identical** logits and token IDs!

## Two phases of KV-cached inference

1. **Prefill** (`prompt_ids`, `pos_offset = 0`):
   - Processes all `P` prompt tokens in parallel.
   - Appends `P` vectors to each layer's cache (`k[h]` and `v[h]` now have length `P`).
   - Uses `logits[-1]` to emit the **first** generated token.
2. **Decode** (repeated `steps - 1` times, input `[last_token]`, `pos_offset = len(ids) - 1`):
   - Embeds the single new token with **`wpe[pos_offset]`** (NOT `wpe[0]`!).
   - Projects only 1 row into `q`, `k_new`, `v_new`.
   - Appends `k_new`, `v_new` to each head's cache (now length `pos_offset + 1`).
   - Attends `q` (1 row, `q_offset = pos_offset`) over all cached keys/values `0..pos_offset`.
   - Uses `logits[-1]` to emit the next token.

## Step by step

1. Add optional `pos_offset: int = 0` to `embed_tokens()`: use `wpe[pos_offset + i]`.
2. Add optional `q_offset: int = 0` to `causal_attention()`: attend to `j in range(min(q_offset + i, len(k) - 1) + 1)`.
3. Add optional `kv_cache: dict | None = None` to `multi_head_attention()`:
   - Capture `q_offset = len(kv_cache["k"][h])` **before** extending the cache.
   - Extend `kv_cache["k"][h]` with `kh_new` and `kv_cache["v"][h]` with `vh_new`.
   - Run `causal_attention(qh, kv_cache["k"][h], kv_cache["v"][h], q_offset=q_offset)`.
4. Wire `kv_cache` through `transformer_block()` and `gpt2_logits()`.
5. Run uncached and cached greedy decode, compare them, and print the JSON summary.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using `wpe[0]` during decode steps** — every decode token must add `wpe[pos_offset]`, its true
  position in the sequence!
- **Reading `q_offset = len(kv_cache["k"][h])` *after* extending the cache** — during prefill that
  would give `q_offset = P` instead of `0`! Always capture `q_offset` before `.extend()`.
- **Sharing one cache dict across all layers** — every layer needs its own independent `{"k": ..., "v": ...}` cache.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 10
python tester.py 10
```

Use `python tester.py -v 10` if you want the full pytest assertion diff.
