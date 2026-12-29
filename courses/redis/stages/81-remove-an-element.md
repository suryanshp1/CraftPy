---
order: 81
id: remove-an-element
title: Remove an element
difficulty: easy
extension: lists
estimate: 20
concepts:
  - LPOP
  - single pop
test: test_81_remove_an_element.py
hints:
  - Use `lst.pop(0)` and `del self.data[key]` if empty.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by `tests/test_81_remove_an_element.py`
    and re-run `python tester.py --only 81 -v` to inspect any mismatch.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `lists` — builds on the base server.

Implement `LPOP <key>` removing and returning the first element (or `$-1\r\n` if missing/empty).

## What you need to know

Delete the key from the store when its last element is popped, matching Redis.

## Wire format example

```text
LPOP l -> "a"
LPOP empty -> $-1\r\n
```

## Step by step

1. Parse the command and arguments for **Remove an element** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Preserve FIFO/LIFO index order and negative-index normalization cleanly; wake blocked `BLPOP` waiters in arrival order and delete empty list keys.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 81`.
4. Confirm your implementation covers these test cases: `lpop single`.
5. Run `python tester.py 81` to confirm every earlier base and `lists` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 81
```

## Common mistakes

- Leaving an empty list behind breaks `TYPE` and `EXISTS` semantics.
