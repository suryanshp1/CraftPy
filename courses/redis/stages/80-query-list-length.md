---
order: 80
id: query-list-length
title: Query list length
difficulty: easy
extension: lists
estimate: 15
concepts:
  - LLEN
test: test_80_query_list_length.py
hints:
  - Return `0` if the key does not exist.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by `tests/test_80_query_list_length.py`
    and re-run `python tester.py --only 80 -v` to inspect any mismatch.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `lists` — builds on the base server.

Implement `LLEN <key>` returning the list length or `0` for missing keys.

## What you need to know

Return a RESP2 integer reply.

## Wire format example

```text
LLEN l -> :3\r\n
LLEN missing -> :0\r\n
```

## Step by step

1. Parse the command and arguments for **Query list length** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Preserve FIFO/LIFO index order and negative-index normalization cleanly; wake blocked `BLPOP` waiters in arrival order and delete empty list keys.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 80`.
4. Confirm your implementation covers these test cases: `llen`.
5. Run `python tester.py 80` to confirm every earlier base and `lists` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 80
```

## Common mistakes

- Returning `None` (`$-1\r\n`) for missing keys instead of `:0\r\n`.
