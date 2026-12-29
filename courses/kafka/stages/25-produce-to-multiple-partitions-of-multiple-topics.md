---
order: 25
id: produce-to-multiple-partitions-of-multiple-topics
title: Produce to multiple partitions of multiple topics
difficulty: easy
extension: producing-messages
estimate: 20
concepts:
  - Produce v11
  - multi-topic batching
  - end-to-end broker
test: test_25_produce_multiple_topics.py
hints:
  - Iterate over every entry in `topic_data` and skip each topic's trailing `TAG_BUFFER` after
    reading its `partition_data` array.
  - Verify `responses` compact array length matches `len(topic_data)`.
ref_files:
  - app/main.py
---

Real Kafka producers batch records across **many topics and many partitions** into a single
`Produce` request to minimize round trips to the broker.

## Your task

Handle a `Produce` v11 request containing multiple topics, each with one or more partitions:
persist every partition's RecordBatch to its own log file and return a matching response for
every topic and partition.

## Step by step

1. Confirm your `handle_produce` loop reads all `topic_count` topics and skips each topic's
   `TAG_BUFFER`.
2. Confirm each topic's response echoes `topic_name` and all of its partition responses.
3. Run the entire test suite across all 25 stages!

## Run the tests

```bash
python tester.py --all
```

Congratulations — you've built a real Apache Kafka broker in pure Python from a blank socket!

## Try it yourself

Run your server in terminal 1:

```bash
python -m app.main
```

In terminal 2, run this stage's test suite (connects to port `9092`):

```bash
python tester.py --only 25
python tester.py 25
```

## Common mistakes

- **Skipping only the partition `TAG_BUFFER` and forgetting the topic `TAG_BUFFER`** — flexible structs append a `\x00` tag byte after *each* topic block too.
- **Grouping responses under a single topic** — mirror the nested structure: one response topic block per requested topic, containing one partition entry per requested partition.
- **Dropping trailing bytes on flexible headers** — tagged-buffer fields (`\x00`) are easy to overlook when encoding `Produce v11, multi-topic batching, end-to-end broker`.
