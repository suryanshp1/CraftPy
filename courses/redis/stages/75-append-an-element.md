---
order: 75
id: append-an-element
title: Append an element
difficulty: easy
extension: lists
estimate: 15
concepts:
  - RPUSH
  - append
test: test_75_append_an_element.py
hints:
  - Use `entry.value.extend(values)` and return `len(entry.value)`.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by `tests/test_75_append_an_element.py`
    and re-run `python tester.py --only 75 -v` to inspect any mismatch.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `lists` — builds on the base server.

Append new elements to the tail of an existing list and return the updated length.

## What you need to know

Verify `entry.kind == "list"` and return `WRONGTYPE` if another type holds that key.

## Wire format example

```text
RPUSH l b -> :2\r\n
```

## Step by step

1. Parse the command and arguments for **Append an element** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Preserve FIFO/LIFO index order and negative-index normalization cleanly; wake blocked `BLPOP` waiters in arrival order and delete empty list keys.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 75`.
4. Confirm your implementation covers these test cases: `append single`.
5. Run `python tester.py 75` to confirm every earlier base and `lists` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 75
```

## Common mistakes

- Overwriting the existing list instead of appending.
