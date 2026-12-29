---
order: 23
id: produce-multiple-records
title: Produce multiple records
difficulty: hard
extension: producing-messages
estimate: 20
concepts:
  - RecordBatch v2
  - multi-record batch
  - COMPACT_NULLABLE_BYTES
test: test_23_produce_multiple_records.py
hints:
  - Because `records` is encoded as `COMPACT_NULLABLE_BYTES`, a multi-record batch is simply a
    longer raw byte slice — make sure `read_compact_bytes()` uses `read_uvarint()` so lengths >= 128
    bytes work!
  - "Break the stage down by checking these test scenarios one by one: `produce multiple records`."
ref_files:
  - app/main.py
---

Producers routinely group many messages into a single `RecordBatch` to amortize network and
disk overhead.

## Your task

Accept a `Produce` v11 request carrying a `RecordBatch` with multiple records and persist the
entire batch intact to disk.

## Step by step

1. Verify `read_compact_bytes()` decodes multi-byte unsigned varints (`uvarint - 1` bytes).
2. Verify `append_partition_log` writes the full `records` byte buffer without truncation.

## Run the tests

```bash
python tester.py
```

## Try it yourself

Run your server in terminal 1:

```bash
python -m app.main
```

In terminal 2, run this stage's test suite (connects to port `9092`):

```bash
python tester.py --only 23
python tester.py 23
```

## Common mistakes

- **Overwriting the log file instead of appending** — open the partition log in `"ab"` mode so earlier batches remain intact for subsequent `Fetch` calls.
- **Parsing only the first record batch** — write the entire `records` byte slice extracted from the request verbatim.
- **Dropping trailing bytes on flexible headers** — tagged-buffer fields (`\x00`) are easy to overlook when encoding `RecordBatch v2, multi-record batch, COMPACT_NULLABLE_BYTES`.
