---
order: 18
id: fetch-multiple-messages-from-disk
title: Fetch multiple messages from disk
difficulty: hard
extension: consuming-messages
estimate: 25
concepts:
  - multiple RecordBatches
  - segment streaming
  - Fetch v16
test: test_18_fetch_multiple_messages.py
hints:
  - Because a partition log file is simply concatenated RecordBatch v2 frames, reading the entire
    file returns every record in every batch.
  - Double-check that your `encode_uvarint` loop handles multi-byte lengths (`>= 128` bytes)
    correctly.
ref_files:
  - app/main.py
---

A real partition log file contains many back-to-back RecordBatch v2 frames, each holding one
or more records.

## Your task

Return **all** RecordBatches stored in the partition log file so the consumer receives every
message in order.

The tester writes two separate RecordBatches (3 messages total) into the partition log and
verifies that your `Fetch` v16 response contains the exact concatenated bytes.

## Step by step

1. Verify `read_partition_log` reads the entire file (`f.read()` with no artificial size cap).
2. Verify `encode_uvarint(len(records) + 1)` encodes lengths `>= 128` across multiple varint
   bytes with the `0x80` continuation bit set on every byte except the last.
3. Verify `frame_response` uses `struct.pack(">i", len(body)) + body` for the full frame size.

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
python tester.py --only 18
python tester.py 18
```

## Common mistakes

- **Returning only the first matching `RecordBatch`** — concatenate *all* batches belonging to the requested topic/partition from the log file.
- **Miscalculating `COMPACT_RECORDS` length** — encode `len(raw_batches) + 1` as an unsigned varint before writing the batch bytes.
- **Dropping trailing bytes on flexible headers** — tagged-buffer fields (`\x00`) are easy to overlook when encoding `multiple RecordBatches, segment streaming, Fetch v16`.
