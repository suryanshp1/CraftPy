---
order: 68
id: tracking-key-modifications
title: Tracking key modifications
difficulty: medium
extension: optimistic-locking
estimate: 25
concepts:
  - CAS
  - aborted EXEC
  - null array
test: test_68_tracking_key_modifications.py
hints:
  - If `any(self.store.version_of(k) != v for k, v in watched.items())`, skip execution and send
    `*-1\r\n`.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_68_tracking_key_modifications.py` and re-run `python tester.py --only 68 -v` to
    inspect any mismatch.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `optimistic-locking` — builds on the base server.

Abort `EXEC` returning the RESP2 null array `*-1\r\n` if any watched key's version changed.

## What you need to know

Check all watched keys **inside** `with self.store.lock:` right before executing the queue so the check-and-execute step is completely atomic.

## Wire format example

```text
Client 2 modifies watched key -> Client 1 EXEC returns *-1\r\n
```

## Step by step

1. Implement **Tracking key modifications** in `app/main.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Track key version/generation numbers (not just values) so an A -> B -> A write between `WATCH` and `EXEC` still aborts the transaction cleanly.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 68`.
4. Confirm your implementation covers these test cases: `watch detects modification`.
5. Run `python tester.py 68` to confirm every earlier base and `optimistic-locking` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 68
```

## Common mistakes

- Returning `*0\r\n` (empty array) instead of `*-1\r\n` (null array) on conflict.
