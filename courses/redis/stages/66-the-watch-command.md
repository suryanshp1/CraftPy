---
order: 66
id: the-watch-command
title: The WATCH command
difficulty: easy
extension: optimistic-locking
estimate: 15
concepts:
  - WATCH
  - optimistic locking
test: test_66_the_watch_command.py
hints:
  - Save `client.watched[key] = self.store.version_of(key)` for every key argument.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by `tests/test_66_the_watch_command.py`
    and re-run `python tester.py --only 66 -v` to inspect any mismatch.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `optimistic-locking` — builds on the base server.

Implement `WATCH <key> [...]` to record the current version of each key and return `+OK\r\n`.

## What you need to know

Maintain a monotonic version counter `self.versions[key]` in the store that increments on every mutation of `key` (including overwrite, delete, or expiry). Storing a version avoids the ABA problem!

## Wire format example

```text
WATCH k -> +OK\r\n
```

## Step by step

1. Parse the command and arguments for **The WATCH command** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Track key version/generation numbers (not just values) so an A -> B -> A write between `WATCH` and `EXEC` still aborts the transaction cleanly.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 66`.
4. Confirm your implementation covers these test cases: `watch command`.
5. Run `python tester.py 66` to confirm every earlier base and `optimistic-locking` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 66
```

## Common mistakes

- Comparing only the current value misses `A -> B -> A` modifications!
