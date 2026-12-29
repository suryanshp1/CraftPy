---
order: 69
id: watching-multiple-keys
title: Watching multiple keys
difficulty: medium
extension: optimistic-locking
estimate: 15
concepts:
  - WATCH
  - multiple keys
test: test_69_watching_multiple_keys.py
hints:
  - Use `client.watched[k] = ...` instead of replacing the entire dict.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_69_watching_multiple_keys.py` and re-run `python tester.py --only 69 -v` to inspect
    any mismatch.
ref_files:
  - app/main.py
  - app/store.py
---

> **Extension:** `optimistic-locking` — builds on the base server.

Support watching multiple keys in one `WATCH` call (or across multiple `WATCH` calls).

## What you need to know

Loop over `args[1:]` and add each key to `client.watched` without overwriting previously watched keys.

## Wire format example

```text
WATCH a b -> aborts if either a OR b changes
```

## Step by step

1. Parse the command and arguments for **Watching multiple keys** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Track key version/generation numbers (not just values) so an A -> B -> A write between `WATCH` and `EXEC` still aborts the transaction cleanly.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 69`.
4. Confirm your implementation covers these test cases: `watch multiple keys`.
5. Run `python tester.py 69` to confirm every earlier base and `optimistic-locking` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 69
```

## Common mistakes

- Only watching `args[1]` and ignoring subsequent key arguments.
