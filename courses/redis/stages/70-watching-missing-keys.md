---
order: 70
id: watching-missing-keys
title: Watching missing keys
difficulty: easy
extension: optimistic-locking
estimate: 15
concepts:
  - WATCH
  - missing key
test: test_70_watching_missing_keys.py
hints:
  - Make sure `versions.get(key, 0)` defaults to `0` and `_bump(key)` always increments it.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_70_watching_missing_keys.py` and re-run `python tester.py --only 70 -v` to inspect
    any mismatch.
ref_files:
  - app/main.py
  - app/store.py
---

> **Extension:** `optimistic-locking` — builds on the base server.

Watching a nonexistent key detects when another client later creates it.

## What you need to know

Because `version_of("ghost")` returns `0` when absent and `SET` bumps it to `1`, version comparison automatically catches creation of missing keys.

## Wire format example

```text
WATCH ghost -> Client 2 SET ghost boo -> Client 1 EXEC returns *-1\r\n
```

## Step by step

1. Parse the command and arguments for **Watching missing keys** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Track key version/generation numbers (not just values) so an A -> B -> A write between `WATCH` and `EXEC` still aborts the transaction cleanly.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 70`.
4. Confirm your implementation covers these test cases: `watch missing key`.
5. Run `python tester.py 70` to confirm every earlier base and `optimistic-locking` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 70
```

## Common mistakes

- Ignoring missing keys inside `WATCH`.
