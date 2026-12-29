---
order: 16
id: fetch-with-an-empty-topic
title: Fetch with an empty topic
difficulty: medium
extension: consuming-messages
estimate: 20
concepts:
- Fetch v16
- COMPACT_NULLABLE_BYTES
- empty partition log
test: test_16_fetch_empty_topic.py
hints:
- Look up the topic by `topic_id` in `meta.topics_by_id`. If both the topic and requested `partition_index`
  exist, return `error_code = 0`.
- Encode empty `records` (`b""`) as `0x01` (length `0 + 1`).
ref_files:
- app/main.py
---

When a topic and partition exist in cluster metadata, even if no messages have been produced
yet, `Fetch` succeeds with `error_code = 0` and empty `records`.

## Your task

For a valid `topic_id` and `partition_index` whose log file is empty (or missing on disk),
return `error_code = 0` and empty `records` bytes (`b""`, encoded as `0x01`).

## Step by step

1. Check `topic = meta.topics_by_id.get(topic_id)`.
2. If `topic is None`: `error_code = 100` (`UNKNOWN_TOPIC_ID`).
3. Else if `partition_index not in topic.partitions`: `error_code = 3`
   (`UNKNOWN_TOPIC_OR_PARTITION`).
4. Else: `error_code = 0` and `records = b""` (we'll read from disk in the next stage!).

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using `0x00` vs `0x01` for empty `records`** — `0x00` encodes `null`, while `0x01`
  encodes empty bytes `b""` (`len(b"") + 1`).

## Try it yourself

Run your server in terminal 1:

```bash
python -m app.main
```

In terminal 2, run this stage's test suite (connects to port `9092`):

```bash
python tester.py --only 16
python tester.py 16
```
