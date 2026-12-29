---
order: 76
id: append-multiple-elements
title: Append multiple elements
difficulty: easy
extension: lists
estimate: 15
concepts:
  - RPUSH
  - variadic
test: test_76_append_multiple_elements.py
hints:
  - Pass `args[2:]` directly to `extend()`.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_76_append_multiple_elements.py` and re-run `python tester.py --only 76 -v` to
    inspect any mismatch.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `lists` — builds on the base server.

Accept one or more elements in a single `RPUSH` command, appending left-to-right.

## What you need to know

`RPUSH l a b c` leaves the list as `["a", "b", "c"]`.

## Wire format example

```text
RPUSH l a b c -> :3\r\n
```

## Step by step

1. Parse the command and arguments for **Append multiple elements** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Preserve FIFO/LIFO index order and negative-index normalization cleanly; wake blocked `BLPOP` waiters in arrival order and delete empty list keys.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 76`.
4. Confirm your implementation covers these test cases: `append multiple`.
5. Run `python tester.py 76` to confirm every earlier base and `lists` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 76
```

## Common mistakes

- Only reading `args[2]` and ignoring extra elements.
