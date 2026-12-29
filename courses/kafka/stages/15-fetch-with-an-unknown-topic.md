---
order: 15
id: fetch-with-an-unknown-topic
title: Fetch with an unknown topic
difficulty: medium
extension: consuming-messages
estimate: 30
concepts:
- Fetch v16
- topic_id UUID
- UNKNOWN_TOPIC_ID
test: test_15_fetch_unknown_topic.py
hints:
- Unlike `DescribeTopicPartitions` (which looks up topics by *name*), `Fetch` v16 identifies topics by
  their 16-byte `topic_id` **UUID**.
- When `topic_id` is not found in cluster metadata, return top-level `error_code = 0` and partition `error_code
  = 100` (`UNKNOWN_TOPIC_ID`).
ref_files:
- app/main.py
---

Since Fetch v13 (KIP-516), Kafka consumers address topics by their **16-byte UUID** instead
of their string name, avoiding ambiguity when a topic is deleted and recreated with the same
name.

## Your task

When a `Fetch` v16 request specifies a `topic_id` that does not exist in `__cluster_metadata-0`,
return a partition response with error code **`100`** (`UNKNOWN_TOPIC_ID`).

## Topic Entry in Fetch v16 Request

```
topic_id               UUID (16 bytes)
partitions             COMPACT_ARRAY of:
  .partition             INT32
  .current_leader_epoch  INT32
  .fetch_offset          INT64
  .last_fetched_epoch    INT32
  .log_start_offset      INT64
  .partition_max_bytes   INT32
  .tag_buffer            TAG_BUFFER
tag_buffer             TAG_BUFFER
```

## Response Entry in Fetch v16

```
topic_id               UUID (16 bytes)
partitions             COMPACT_ARRAY of:
  .partition_index         INT32
  .error_code              INT16 (100 = UNKNOWN_TOPIC_ID)
  .high_watermark          INT64 (0)
  .last_stable_offset      INT64 (0)
  .log_start_offset        INT64 (0)
  .aborted_transactions    COMPACT_ARRAY (0x01 = empty)
  .preferred_read_replica  INT32 (-1)
  .records                 COMPACT_NULLABLE_BYTES (0x01 = empty bytes)
  .tag_buffer              0x00
tag_buffer             0x00
```

## Step by step

1. Index `TopicMeta` by both name (`topics_by_name`) and 16-byte `topic_id` (`topics_by_id`).
2. Parse every requested `(topic_id, [partition_index, ...])`.
3. Look up `meta.topics_by_id.get(topic_id)`. When `None`, emit partition `error_code = 100`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Setting `error_code = 100` at the top level instead of per partition** — top-level
  `error_code` stays `0`; `100` goes in the partition response entry.
- **Returning `3` instead of `100`** — `3` is `UNKNOWN_TOPIC_OR_PARTITION` (used when the
  topic exists but the partition doesn't); an unknown `topic_id` uses **`100`**.

## Try it yourself

Run your server in terminal 1:

```bash
python -m app.main
```

In terminal 2, run this stage's test suite (connects to port `9092`):

```bash
python tester.py --only 15
python tester.py 15
```
