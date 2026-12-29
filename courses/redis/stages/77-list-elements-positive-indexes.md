---
order: 77
id: list-elements-positive-indexes
title: List elements (positive indexes)
difficulty: easy
extension: lists
estimate: 20
concepts:
  - LRANGE
  - inclusive indexing
test: test_77_list_elements_positive_indexes.py
hints:
  - Clamp `stop` to `len(lst) - 1`.
  - Return `[]` when key is missing or `start >= len(lst)`.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `lists` — builds on the base server.

Implement `LRANGE <key> <start> <stop>` with inclusive bounds.

## What you need to know

Unlike Python slices (`lst[start:stop]`), Redis `LRANGE` **includes** `stop` (`lst[start:stop+1]`). Missing keys or `start > stop` return empty array `*0\r\n`.

## Wire format example

```text
LRANGE l 0 1 -> ["a", "b"]
```

## Step by step

1. Parse the command and arguments for **List elements (positive indexes)** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Preserve FIFO/LIFO index order and negative-index normalization cleanly; wake blocked `BLPOP` waiters in arrival order and delete empty list keys.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 77`.
4. Confirm your implementation covers these test cases: `lrange positive`.
5. Run `python tester.py 77` to confirm every earlier base and `lists` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 77
```

## Common mistakes

- Forgetting `+ 1` on the stop index.
- Returning `$-1\r\n` instead of `*0\r\n` for missing keys.
