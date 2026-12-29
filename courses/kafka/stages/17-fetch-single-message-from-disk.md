---
order: 17
id: fetch-single-message-from-disk
title: Fetch single message from disk
difficulty: hard
extension: consuming-messages
estimate: 40
concepts:
- partition log
- RecordBatch v2
- disk I/O
- COMPACT_NULLABLE_BYTES
test: test_17_fetch_single_message.py
hints:
- Partition logs live at `<log_dir>/<topic_name>-<partition_index>/00000000000000000000.log`.
- Because Kafka stores messages on disk in the exact same RecordBatch v2 wire format, you can read the
  raw bytes and send them directly as `records` (`encode_uvarint(len(data) + 1) + data`)!
ref_files:
- app/main.py
---

One of Apache Kafka's greatest architectural strengths is that **the on-disk storage format
and the network wire format are identical**: `RecordBatch v2`. Real brokers don't even decode
messages when serving consumers — they stream raw segment bytes straight to the socket (in
production, using the OS `sendfile()` syscall).

## Your task

Read `<log_dir>/<topic_name>-<partition_index>/00000000000000000000.log` and return its exact
raw bytes in the `records` field of the `Fetch` v16 partition response.

## Step by step

1. Write a helper `read_partition_log(log_dir, topic_name, partition_index)`:
   ```python
   path = os.path.join(log_dir, f"{topic_name}-{partition_index}", "00000000000000000000.log")
   if not os.path.isfile(path):
       return b""
   with open(path, "rb") as f:
       return f.read()
   ```
2. In `handle_fetch`, when the topic and partition are valid, set
   `records = read_partition_log(log_dir, topic.name, part_index)`.
3. Encode `records` as `COMPACT_NULLABLE_BYTES`: `encode_uvarint(len(records) + 1) + records`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Forgetting `len(records) + 1` can be multi-byte** — a RecordBatch is easily > 127 bytes,
  so `records` length MUST use `encode_uvarint(len(records) + 1)`, not a single byte!
- **Reading using `topic_id` instead of `topic.name`** — partition directories on disk are
  named `<topic_name>-<partition_index>`, not `<uuid>-<partition_index>`.

## Try it yourself

Run your server in terminal 1:

```bash
python -m app.main
```

In terminal 2, run this stage's test suite (connects to port `9092`):

```bash
python tester.py --only 17
python tester.py 17
```
