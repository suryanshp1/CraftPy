---
order: 47
id: query-entries-from-stream
title: Query entries from stream
difficulty: medium
extension: streams
estimate: 25
concepts:
  - XRANGE
  - inclusive bounds
test: test_47_query_entries_from_stream.py
hints:
  - Filter with `start_tuple <= id_tuple <= end_tuple`.
  - Flatten field-value pairs into `[f1, v1, f2, v2, ...]`.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `streams` — builds on the base server.

Implement `XRANGE <key> <start> <end>` returning entries inclusively between `start` and `end`.

## What you need to know

Each returned entry is a 2-element array: `[entry_id, [field1, val1, field2, val2, ...]]`. If the sequence part is omitted, start defaults to `0` and end defaults to max int.

## Wire format example

```text
XRANGE s 0-2 0-3 -> [["0-2", ["k", "v2"]], ["0-3", ["k", "v3"]]]
```

## Step by step

1. Parse the command and arguments for **Query entries from stream** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Enforce strict stream ID monotonicity (`ms-seq`): auto-generate missing sequence/timestamp parts accurately and never mutate earlier entries in place.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 47`.
4. Confirm your implementation covers these test cases: `xrange entries`.
5. Run `python tester.py 47` to confirm every earlier base and `streams` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 47
```

## Common mistakes

- Using exclusive bounds instead of inclusive `<=`.
- Returning fields as nested pairs instead of a flat alternating array.
