---
order: 8
id: include-describetopicpartitions-in-apiversions
title: Include DescribeTopicPartitions in ApiVersions
difficulty: medium
extension: listing-partitions
estimate: 15
concepts:
  - ApiVersions
  - DescribeTopicPartitions
  - API key 75
test: test_08_apiversions_describe_topic.py
hints:
  - Add `(75, 0, 0)` to your `SUPPORTED_APIS` list.
  - Remember to keep `api_keys` compact array length equal to `len(SUPPORTED_APIS) + 1`.
ref_files:
  - app/main.py
---

Before querying partition leaders and replicas, a Kafka client checks `ApiVersions` to verify
whether the broker supports **`DescribeTopicPartitions` (API key `75`, version `0`)**.

## Your task

Add an entry for `DescribeTopicPartitions` to the `api_keys` array returned by `ApiVersions`:

- `api_key`: `75`
- `min_version`: `0`
- `max_version`: `0`

## Step by step

1. Update `SUPPORTED_APIS` in `app/main.py`:
   ```python
   SUPPORTED_APIS = [
       (18, 0, 4),  # ApiVersions
       (75, 0, 0),  # DescribeTopicPartitions
   ]
   ```
2. Verify that your `ApiVersions` encoder iterates over `SUPPORTED_APIS` and writes
   `encode_uvarint(len(SUPPORTED_APIS) + 1)` before the entries.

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
python tester.py --only 8
python tester.py 8
```

## Common mistakes

- **Wrong API key or version range** — `DescribeTopicPartitions` is key `75` with `min_version=0, max_version=0`.
- **Missing trailing `TAG_BUFFER` (`\x00`)** — flexible `ApiVersions` v4 responses need an empty tag byte per API entry and at the end of the body.
- **Dropping trailing bytes on flexible headers** — tagged-buffer fields (`\x00`) are easy to overlook when encoding `ApiVersions, DescribeTopicPartitions, API key 75`.
