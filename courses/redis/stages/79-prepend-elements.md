---
order: 79
id: prepend-elements
title: Prepend elements
difficulty: easy
extension: lists
estimate: 15
concepts:
  - LPUSH
  - prepend order
test: test_79_prepend_elements.py
hints:
  - "Loop `for v in values: lst.insert(0, v)`."
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by `tests/test_79_prepend_elements.py`
    and re-run `python tester.py --only 79 -v` to inspect any mismatch.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `lists` — builds on the base server.

Implement `LPUSH <key> <v1> [<v2> ...]` inserting elements at the head one by one.

## What you need to know

Subtle Redis rule: `LPUSH l a b c` pushes `a`, then `b` in front of `a`, then `c` in front of `b`, resulting in `["c", "b", "a"]`!

## Wire format example

```text
LPUSH l a b c -> ["c", "b", "a"]
```

## Step by step

1. Parse the command and arguments for **Prepend elements** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Preserve FIFO/LIFO index order and negative-index normalization cleanly; wake blocked `BLPOP` waiters in arrival order and delete empty list keys.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 79`.
4. Confirm your implementation covers these test cases: `lpush elements`.
5. Run `python tester.py 79` to confirm every earlier base and `lists` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 79
```

## Common mistakes

- Prepending the slice verbatim (`values + lst`) gives the wrong order `["a", "b", "c"]`.
