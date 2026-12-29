---
order: 44
id: validating-entry-ids
title: Validating entry IDs
difficulty: easy
extension: streams
estimate: 25
concepts:
  - stream ID validation
  - error replies
test: test_44_validating_entry_ids.py
hints:
  - Return exact Redis error prefixes starting with `-ERR`.
  - Compare tuples `(ms, seq)`, not strings (since `"10-0" > "2-0"`!).
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `streams` — builds on the base server.

Reject entry IDs `<= 0-0` and IDs equal to or smaller than the stream's top entry.

## What you need to know

Stream IDs are strictly monotonic tuples `(ms, seq)`. Validate both `(ms, seq) > (0, 0)` and (if non-empty) `(ms, seq) > (last_ms, last_seq)`.

## Wire format example

```text
XADD s 0-0 k v -> -ERR The ID specified in XADD must be greater than 0-0
```

## Step by step

1. Parse the command and arguments for **Validating entry IDs** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Enforce strict stream ID monotonicity (`ms-seq`): auto-generate missing sequence/timestamp parts accurately and never mutate earlier entries in place.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 44`.
4. Confirm your implementation covers these test cases: `validate stream ids`.
5. Run `python tester.py 44` to confirm every earlier base and `streams` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 44
```

## Common mistakes

- Comparing IDs lexicographically as strings instead of integer tuples.
