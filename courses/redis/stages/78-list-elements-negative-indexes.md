---
order: 78
id: list-elements-negative-indexes
title: List elements (negative indexes)
difficulty: easy
extension: lists
estimate: 15
concepts:
  - LRANGE
  - negative indices
test: test_78_list_elements_negative_indexes.py
hints:
  - Translate negative indexes *before* clamping to `[0, n - 1]`.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_78_list_elements_negative_indexes.py` and re-run `python tester.py --only 78 -v` to
    inspect any mismatch.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `lists` — builds on the base server.

Support negative indexes counting from the end of the list (`-1` = last element).

## What you need to know

Translate `s = n + start if start < 0 else start` and clamp `s < 0` to `0`.

## Wire format example

```text
LRANGE l -2 -1 -> ["c", "d"]
```

## Step by step

1. Parse the command and arguments for **List elements (negative indexes)** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Preserve FIFO/LIFO index order and negative-index normalization cleanly; wake blocked `BLPOP` waiters in arrival order and delete empty list keys.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 78`.
4. Confirm your implementation covers these test cases: `lrange negative`.
5. Run `python tester.py 78` to confirm every earlier base and `lists` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 78
```

## Common mistakes

- Leaving negative `s` unclamped produces empty slices in Python.
