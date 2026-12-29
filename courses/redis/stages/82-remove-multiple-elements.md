---
order: 82
id: remove-multiple-elements
title: Remove multiple elements
difficulty: easy
extension: lists
estimate: 20
concepts:
  - LPOP
  - count
test: test_82_remove_multiple_elements.py
hints:
  - Slice `taken = lst[:count]; del lst[:count]`.
  - Delete the key if empty after popping.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `lists` — builds on the base server.

Support the optional `count` argument on `LPOP <key> [count]`, returning an array of removed elements.

## What you need to know

If `count` exceeds list length, return all remaining elements. If key is missing, return `$-1\r\n`.

## Wire format example

```text
LPOP l 2 -> ["a", "b"]
```

## Step by step

1. Parse the command and arguments for **Remove multiple elements** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Preserve FIFO/LIFO index order and negative-index normalization cleanly; wake blocked `BLPOP` waiters in arrival order and delete empty list keys.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 82`.
4. Confirm your implementation covers these test cases: `lpop multiple`.
5. Run `python tester.py 82` to confirm every earlier base and `lists` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 82
```

## Common mistakes

- Raising `IndexError` when `count > len(lst)`.
