---
order: 24
id: produce-to-multiple-partitions
title: Produce to multiple partitions
difficulty: easy
extension: producing-messages
estimate: 15
concepts:
  - Produce v11
  - batching across partitions
test: test_24_produce_multiple_partitions.py
hints:
  - Iterate over every entry in `partition_data` for each topic, appending each partition's records
    to its own `<topic>-<partition>/00000000000000000000.log`.
  - "Break the stage down by checking these test scenarios one by one: `produce multiple
    partitions`."
ref_files:
  - app/main.py
---

A single `Produce` request can send separate RecordBatches to multiple partitions of the same
topic at once.

## Your task

Handle multiple partition entries within one topic in a `Produce` v11 request, persisting each
partition's records to its respective log file and returning a response entry for every
partition.

## Step by step

1. Confirm your parser reads all `part_count` entries (and skips each partition's trailing
   `TAG_BUFFER`).
2. Confirm your response writes `encode_compact_array_len(len(partitions))` followed by each
   partition response.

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
python tester.py --only 24
python tester.py 24
```

## Common mistakes

- **Stopping the partition loop after the first entry** — consume all `partition_data` entries in order, advancing past each trailing `TAG_BUFFER`.
- **Mixing up partition indexes in the response** — echo each partition's exact `index` alongside its own `error_code` and base offset.
- **Dropping trailing bytes on flexible headers** — tagged-buffer fields (`\x00`) are easy to overlook when encoding `Produce v11, batching across partitions`.
