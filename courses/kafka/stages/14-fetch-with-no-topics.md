---
order: 14
id: fetch-with-no-topics
title: Fetch with no topics
difficulty: medium
extension: consuming-messages
estimate: 25
concepts:
- Fetch v16
- Response Header v1
- empty responses
test: test_14_fetch_no_topics.py
hints:
- '`Fetch` v16 uses **Response Header v1**: `correlation_id` (`INT32`) + `TAG_BUFFER` (`0x00`).'
- After header v1, write `throttle_time_ms` (`INT32 = 0`), `error_code` (`INT16 = 0`), `session_id` (`INT32
  = 0`), `responses` (`0x01` empty compact array), and trailing `TAG_BUFFER` (`0x00`).
ref_files:
- app/main.py
---

Let's start implementing **`Fetch` (API key `1`, version `16`)** with the simplest possible
case: a consumer sends a Fetch request containing an empty `topics` array.

## Your task

Handle `Fetch` v16 requests with no topics and return a valid empty Fetch response.

## Fetch v16 Request Body (after Header v2)

```
max_wait_ms            INT32
min_bytes              INT32
max_bytes              INT32
isolation_level        INT8
session_id             INT32
session_epoch          INT32
topics                 COMPACT_ARRAY
forgotten_topics_data  COMPACT_ARRAY
rack_id                COMPACT_STRING
tag_buffer             TAG_BUFFER
```

## Fetch v16 Response (Header v1 + Body v16)

```
correlation_id         INT32
header.tag_buffer      0x00
throttle_time_ms       INT32 (0)
error_code             INT16 (0)
session_id             INT32 (0)
responses              COMPACT_ARRAY (0x01 = empty)
tag_buffer             0x00
```

## Step by step

1. Route `api_key == 1` in `handle_client` to `handle_fetch`.
2. Read the fixed Fetch v16 header fields (`max_wait_ms`, `min_bytes`, `max_bytes`,
   `isolation_level`, `session_id`, `session_epoch`) and the `topics` compact array length.
3. Return the framed Response Header v1 + empty Fetch body.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using Response Header v0** — unlike `ApiVersions`, `Fetch` v16 requires `0x00` right
  after `correlation_id`.
- **Forgetting `error_code` is `INT16` while `throttle_time_ms` and `session_id` are `INT32`**
  (`struct.pack(">ihi", 0, 0, 0)`).

## Try it yourself

Run your server in terminal 1:

```bash
python -m app.main
```

In terminal 2, run this stage's test suite (connects to port `9092`):

```bash
python tester.py --only 14
python tester.py 14
```
