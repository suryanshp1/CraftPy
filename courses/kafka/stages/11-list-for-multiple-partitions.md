---
order: 11
id: list-for-multiple-partitions
title: List for multiple partitions
difficulty: hard
extension: listing-partitions
estimate: 25
concepts:
- multiple partitions
- KRaft
- sorting
test: test_11_describe_multiple_partitions.py
hints:
- Store partitions in a `dict[int, PartitionMeta]` keyed by `partition_id` inside each `TopicMeta`.
- Sort partitions by `partition_id` when building the `DescribeTopicPartitions` response.
ref_files:
- app/main.py
---

Production Kafka topics are split across many partitions so reads and writes scale horizontally
across brokers. Each partition can have a different leader, epoch, replica set, and ISR.

## Your task

Return **all** partitions recorded for a topic in `__cluster_metadata-0`, sorted by
`partition_index`.

## Step by step

1. Ensure your metadata parser does **not** overwrite a single partition field on `TopicMeta`;
   instead append/store into `topic.partitions[partition_id] = PartitionMeta(...)`.
2. Ensure your loop processes **every** record in **every** batch in `00000000000000000000.log`.
3. In `handle_describe_topic_partitions`, iterate over `sorted(topic.partitions)` and encode
   each partition's `partition_index`, `leader_id`, `leader_epoch`, `replicas`, and `isr`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Stopping after the first `PartitionRecord` or first batch** — KRaft writes metadata updates
  across one or more RecordBatches.
- **Wrong `COMPACT_ARRAY` length** — encode `len(parts) + 1`, not `len(parts)`.

## Try it yourself

Run your server in terminal 1:

```bash
python -m app.main
```

In terminal 2, run this stage's test suite (connects to port `9092`):

```bash
python tester.py --only 11
python tester.py 11
```
