---
order: 50
id: query-single-stream-using-xread
title: Query single stream using XREAD
difficulty: medium
extension: streams
estimate: 25
concepts:
  - XREAD
  - exclusive lower bound
test: test_50_query_single_stream_using_xread.py
hints:
  - Parse `STREAMS` keyword, then split remaining arguments evenly into keys and IDs.
  - Filter with `id_tuple > start_tuple`.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `streams` — builds on the base server.

Implement `XREAD STREAMS <key> <id>` returning entries strictly greater than `<id>`.

## What you need to know

Unlike `XRANGE` (inclusive), `XREAD` is **exclusive** (`id_tuple > start_tuple`) so consumers never re-read the last processed event. The reply wraps matches as `[[stream_key, [entries...]], ...]`.

## Wire format example

```text
XREAD STREAMS s 0-1 -> [["s", [["0-2", ["temp", "20"]]]]]
```

## Step by step

1. Parse the command and arguments for **Query single stream using XREAD** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Enforce strict stream ID monotonicity (`ms-seq`): auto-generate missing sequence/timestamp parts accurately and never mutate earlier entries in place.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 50`.
4. Confirm your implementation covers these test cases: `xread single stream`.
5. Run `python tester.py 50` to confirm every earlier base and `streams` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 50
```

## Common mistakes

- Using `>=` instead of `>` re-delivers the cursor entry.
- Forgetting the outer `[stream_key, entries]` wrapper.
