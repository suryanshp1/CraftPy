---
order: 48
id: query-with-minus
title: Query with -
difficulty: easy
extension: streams
estimate: 15
concepts:
  - XRANGE
  - minimum bound -
test: test_48_query_with_minus.py
hints:
  - Map `"-"` to `(0, 0)` before comparing tuples.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by `tests/test_48_query_with_minus.py`
    and re-run `python tester.py --only 48 -v` to inspect any mismatch.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `streams` — builds on the base server.

Support `-` as the minimum possible start ID in `XRANGE`.

## What you need to know

Treat `start == "-"` as `(0, 0)` so all entries up to `end` are included.

## Wire format example

```text
XRANGE s - 0-2
```

## Step by step

1. Parse the command and arguments for **Query with -** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Enforce strict stream ID monotonicity (`ms-seq`): auto-generate missing sequence/timestamp parts accurately and never mutate earlier entries in place.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 48`.
4. Confirm your implementation covers these test cases: `xrange minus`.
5. Run `python tester.py 48` to confirm every earlier base and `streams` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 48
```

## Common mistakes

- Trying to call `int("-")`.
