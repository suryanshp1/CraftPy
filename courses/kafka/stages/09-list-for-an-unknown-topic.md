---
order: 9
id: list-for-an-unknown-topic
title: List for an unknown topic
difficulty: medium
extension: listing-partitions
estimate: 35
concepts:
- DescribeTopicPartitions
- header v2
- header v1
- COMPACT_STRING
- UUID
test: test_09_describe_unknown_topic.py
hints:
- 'Unlike `ApiVersions`, `DescribeTopicPartitions` uses **Response Header v1**: `correlation_id` (`INT32`)
  followed by a `TAG_BUFFER` (`0x00`).'
- In Request Header v2, skip `client_id` (`INT16` length + bytes, or `-1` for null) and the header `TAG_BUFFER`
  before reading the body.
- 'For an unknown topic: `error_code = 3` (`UNKNOWN_TOPIC_OR_PARTITION`), `topic_id = b''\x00'' * 16`,
  empty `partitions` (`0x01`), `next_cursor = -1` (`0xff`).'
ref_files:
- app/main.py
---

When a client sends **`DescribeTopicPartitions` (API key `75`, version `0`)** for a topic that
does not exist on the broker, Kafka returns error code **`3`** (`UNKNOWN_TOPIC_OR_PARTITION`)
with an all-zero UUID and an empty partition list.

## Your task

Parse `DescribeTopicPartitions` v0 requests and return an unknown-topic response for any topic
not found in the broker's metadata.

## Request format (Header v2 + Body v0)

Header v2 (after `api_key`, `api_version`, `correlation_id`):
- `client_id`: `NULLABLE_STRING` (`INT16` len; `-1` if null, else `len` UTF-8 bytes)
- `tag_buffer`: `TAG_BUFFER`

Body v0:
- `topics`: `COMPACT_ARRAY` of `{ name: COMPACT_STRING, tag_buffer: TAG_BUFFER }`
- `response_partition_limit`: `INT32`
- `cursor`: nullable struct (`0xff` for null)
- `tag_buffer`: `TAG_BUFFER`

## Response format (Header v1 + Body v0)

- `correlation_id`: `INT32`
- `header.tag_buffer`: `0x00`  ← **Header v1!**
- `throttle_time_ms`: `INT32` (`0`)
- `topics`: `COMPACT_ARRAY` of:
  - `error_code`: `INT16` (`3`)
  - `name`: `COMPACT_STRING` (echo requested name)
  - `topic_id`: `UUID` (16 zero bytes)
  - `is_internal`: `INT8` (`0`)
  - `partitions`: `COMPACT_ARRAY` (`0x01` = empty)
  - `topic_authorized_operations`: `INT32` (`0x00000DF8`)
  - `tag_buffer`: `0x00`
- `next_cursor`: `INT8` (`-1` = `0xff`, null)
- `tag_buffer`: `0x00`

## Step by step

1. Parse `client_id` and skip header `TAG_BUFFER` for request header v2.
2. Build a `BufferReader` class with `read_i8`, `read_i16`, `read_i32`, `read_uvarint`,
   `read_compact_string`, `read_compact_array_len`, and `skip_tag_buffer`.
3. Route `api_key == 75` to `handle_describe_topic_partitions`.
4. Emit Response Header v1 + unknown topic entry + `next_cursor = -1` + trailing `0x00`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Omitting the header `TAG_BUFFER`** — Response Header v1 requires `0x00` right after
  `correlation_id` (unlike `ApiVersions`).
- **Using `NULLABLE_STRING` for topic names** — in flexible versions, body strings are
  `COMPACT_STRING` (uvarint `len + 1`).

## Try it yourself

Run your server in terminal 1:

```bash
python -m app.main
```

In terminal 2, run this stage's test suite (connects to port `9092`):

```bash
python tester.py --only 9
python tester.py 9
```
