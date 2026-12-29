---
order: 53
id: blocking-reads-without-timeout
title: Blocking reads without timeout
difficulty: medium
extension: streams
estimate: 20
concepts:
  - XREAD BLOCK 0
  - indefinite wait
test: test_53_blocking_reads_without_timeout.py
hints:
  - Set `deadline = None if block_ms == 0 else time.monotonic() + block_ms / 1000.0`.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_53_blocking_reads_without_timeout.py` and re-run `python tester.py --only 53 -v` to
    inspect any mismatch.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `streams` — builds on the base server.

When `BLOCK 0` is specified, wait indefinitely until a matching entry arrives.

## What you need to know

Keep checking the deadline only when `block_ms > 0`; when `block_ms == 0`, call `stream_cond.wait()` without a timeout inside the loop.

## Wire format example

```text
XREAD BLOCK 0 STREAMS s 0-0
```

## Step by step

1. Parse the command and arguments for **Blocking reads without timeout** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Enforce strict stream ID monotonicity (`ms-seq`): auto-generate missing sequence/timestamp parts accurately and never mutate earlier entries in place.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 53`.
4. Confirm your implementation covers these test cases: `xread blocking indefinite`.
5. Run `python tester.py 53` to confirm every earlier base and `streams` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 53
```

## Common mistakes

- Treating `0` as "timeout in 0 milliseconds" instead of "block forever".
