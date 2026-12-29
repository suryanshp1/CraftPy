---
order: 51
id: query-multiple-streams-using-xread
title: Query multiple streams using XREAD
difficulty: medium
extension: streams
estimate: 20
concepts:
  - XREAD
  - multiple streams
test: test_51_query_multiple_streams_using_xread.py
hints:
  - Split with `half = len(rest) // 2`.
  - Pair `rest[i]` with `rest[i + half]`.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `streams` — builds on the base server.

Support querying multiple streams in one `XREAD` call.

## What you need to know

The first half of the arguments after `STREAMS` are keys; the second half are their corresponding start IDs. Omit streams that have no matching entries.

## Wire format example

```text
XREAD STREAMS s1 s2 0-0 0-0
```

## Step by step

1. Parse the command and arguments for **Query multiple streams using XREAD** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Enforce strict stream ID monotonicity (`ms-seq`): auto-generate missing sequence/timestamp parts accurately and never mutate earlier entries in place.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 51`.
4. Confirm your implementation covers these test cases: `xread multiple streams`.
5. Run `python tester.py 51` to confirm every earlier base and `streams` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 51
```

## Common mistakes

- Interleaving `[key1, id1, key2, id2]` instead of Redis's `[key1, key2, id1, id2]`.
