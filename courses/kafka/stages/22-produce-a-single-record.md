---
order: 22
id: produce-a-single-record
title: Produce a single record
difficulty: hard
extension: producing-messages
estimate: 35
concepts:
- persistence
- append-only log
- thread safety
- locking
test: test_22_produce_single_record.py
hints:
- Write the raw `records` bytes to `<log_dir>/<topic_name>-<partition_index>/00000000000000000000.log`
  in append binary mode (`'ab'`).
- Protect file writes and reads with a shared `threading.Lock()` so concurrent producers and consumers
  never interleave bytes.
ref_files:
- app/main.py
---

Acknowledging a Produce request means nothing unless the bytes are actually persisted to disk
so consumers can read them back with `Fetch`.

## Your task

When a `Produce` v11 request targets a valid topic and partition, append its raw `records`
bytes to `<log_dir>/<topic_name>-<partition_index>/00000000000000000000.log` (creating parent
directories if needed).

The tester produces a RecordBatch containing one record, checks the bytes directly on disk,
and then sends a `Fetch` v16 request to verify an end-to-end Produce → Fetch round-trip!

## Step by step

1. Create a module-level `_LOG_LOCK = threading.Lock()`.
2. Write `append_partition_log(log_dir, topic_name, partition_index, records)`:
   ```python
   def append_partition_log(log_dir, topic_name, partition_index, records):
       if not log_dir or not records:
           return
       path = partition_log_path(log_dir, topic_name, partition_index)
       with _LOG_LOCK:
           os.makedirs(os.path.dirname(path), exist_ok=True)
           with open(path, "ab") as f:
               f.write(records)
   ```
3. Guard `read_partition_log` with the same `_LOG_LOCK`.
4. Call `append_partition_log` inside `handle_produce` only when the topic and partition are
   valid.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Opening with `'wb'` instead of `'ab'`** — overwriting the file wipes out previous batches.
- **Writing before validating** — never create directories or files for unknown topics or
  partitions.

## Try it yourself

Run your server in terminal 1:

```bash
python -m app.main
```

In terminal 2, run this stage's test suite (connects to port `9092`):

```bash
python tester.py --only 22
python tester.py 22
```
