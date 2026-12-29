---
order: 49
id: query-with-plus
title: Query with +
difficulty: easy
extension: streams
estimate: 15
concepts:
  - XRANGE
  - maximum bound +
test: test_49_query_with_plus.py
hints:
  - Map `"+"` to a sentinel max tuple before comparing.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by `tests/test_49_query_with_plus.py`
    and re-run `python tester.py --only 49 -v` to inspect any mismatch.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `streams` — builds on the base server.

Support `+` as the maximum possible end ID in `XRANGE`.

## What you need to know

Treat `end == "+"` as `((1 << 63) - 1, (1 << 63) - 1)` so all entries from `start` onward are included.

## Wire format example

```text
XRANGE s 0-2 +
```

## Step by step

1. Parse the command and arguments for **Query with +** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Enforce strict stream ID monotonicity (`ms-seq`): auto-generate missing sequence/timestamp parts accurately and never mutate earlier entries in place.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 49`.
4. Confirm your implementation covers these test cases: `xrange plus`.
5. Run `python tester.py 49` to confirm every earlier base and `streams` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 49
```

## Common mistakes

- Trying to parse `"+"` as an integer.
