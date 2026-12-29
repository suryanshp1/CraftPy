---
order: 20
id: respond-for-invalid-topic-or-partition
title: Respond for invalid topic or partition
difficulty: medium
extension: producing-messages
estimate: 35
concepts:
- Produce v11
- validation
- error_code 3
- Response Header v1
test: test_20_produce_invalid.py
hints:
- Look up the topic by `name` in `meta.topics_by_name`, then check `partition_index in topic.partitions`.
- 'For an invalid topic or partition: `error_code = 3`, `base_offset = -1`, `log_append_time_ms = -1`,
  `log_start_offset = -1`.'
- '`Produce` v11 uses **Response Header v1** (`correlation_id` + `0x00`).'
ref_files:
- app/main.py
---

When a producer tries to append records to a topic that doesn't exist — or to a partition
index that isn't configured for that topic — the broker must reject it with error code **`3`**
(`UNKNOWN_TOPIC_OR_PARTITION`) and `-1` offsets.

## Your task

Parse **`Produce` (API key `0`, version `11`)** requests and return error code `3` whenever
either the topic name or partition index is absent from cluster metadata.

## Produce v11 Request Body (after Header v2)

```
transactional_id    COMPACT_NULLABLE_STRING
acks                INT16
timeout_ms          INT32
topic_data          COMPACT_ARRAY of:
  .name               COMPACT_STRING
  .partition_data     COMPACT_ARRAY of:
    .index              INT32
    .records            COMPACT_NULLABLE_BYTES
    .tag_buffer         TAG_BUFFER
  .tag_buffer         TAG_BUFFER
tag_buffer          TAG_BUFFER
```

## Produce v11 Response (Header v1 + Body v11)

```
correlation_id        INT32
header.tag_buffer     0x00
responses             COMPACT_ARRAY of:
  .name                 COMPACT_STRING
  .partition_responses  COMPACT_ARRAY of:
    .index                INT32
    .error_code           INT16 (3 for invalid)
    .base_offset          INT64 (-1 for invalid)
    .log_append_time_ms   INT64 (-1)
    .log_start_offset     INT64 (-1 for invalid)
    .record_errors        COMPACT_ARRAY (0x01 = empty)
    .error_message        COMPACT_NULLABLE_STRING (0x00 = null)
    .tag_buffer           0x00
  .tag_buffer           0x00
throttle_time_ms      INT32 (0)
tag_buffer            0x00
```

## Step by step

1. Route `api_key == 0` in `handle_client` to `handle_produce`.
2. Parse `transactional_id`, `acks`, `timeout_ms`, and `topic_data`.
3. Look up `topic = meta.topics_by_name.get(topic_name)`.
4. If `topic is None or part_index not in topic.partitions`, emit `error_code = 3` and
   `base_offset = log_append_time_ms = log_start_offset = -1`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Notice field order** — in `Produce` v11, `throttle_time_ms` is at the **end** of the
  response body (after `responses`), unlike `DescribeTopicPartitions` and `Fetch` where it
  comes near the start!
- **Using `COMPACT_STRING` empty (`0x01`) for `error_message` instead of null (`0x00`)** —
  null is `0x00`.

## Try it yourself

Run your server in terminal 1:

```bash
python -m app.main
```

In terminal 2, run this stage's test suite (connects to port `9092`):

```bash
python tester.py --only 20
python tester.py 20
```
