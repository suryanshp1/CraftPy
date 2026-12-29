---
order: 21
id: respond-for-valid-topic-and-partition
title: Respond for valid topic and partition
difficulty: medium
extension: producing-messages
estimate: 20
concepts:
  - Produce v11
  - base_offset
  - log_start_offset
test: test_21_produce_valid.py
hints:
  - When `topic is not None and part_index in topic.partitions`, return `error_code = 0`,
    `base_offset = 0`, `log_append_time_ms = -1`, `log_start_offset = 0`.
  - "Break the stage down by checking these test scenarios one by one: `produce valid topic and
    partition`."
ref_files:
  - app/main.py
---

When the target topic and partition both exist in `__cluster_metadata-0`, the broker accepts
the Produce request and acknowledges it with `error_code = 0` and offset metadata.

## Your task

For a valid topic name and partition index in a `Produce` v11 request, return:

- `error_code`: `0` (`NONE`)
- `base_offset`: `0`
- `log_append_time_ms`: `-1`
- `log_start_offset`: `0`
- `record_errors`: `[]` (`0x01`)
- `error_message`: `null` (`0x00`)

## Step by step

1. Check `valid = topic is not None and part_index in topic.partitions`.
2. When `valid`, set `err = 0`, `base_offset = 0`, `log_start_offset = 0`.
3. Otherwise keep `err = 3`, `base_offset = -1`, `log_start_offset = -1`.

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
python tester.py --only 21
python tester.py 21
```

## Common mistakes

- **Returning `UNKNOWN_TOPIC_OR_PARTITION` (3) for a valid topic** — verify both topic name and partition index exist in the loaded KRaft metadata log.
- **Skipping the response `throttle_time_ms` field** — `Produce` v11 ends with a 4-byte int32 `throttle_time_ms` plus a trailing `TAG_BUFFER`.
- **Dropping trailing bytes on flexible headers** — tagged-buffer fields (`\x00`) are easy to overlook when encoding `Produce v11, base_offset, log_start_offset`.
