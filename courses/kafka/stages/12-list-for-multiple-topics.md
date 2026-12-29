---
order: 12
id: list-for-multiple-topics
title: List for multiple topics
difficulty: hard
extension: listing-partitions
estimate: 25
concepts:
- multiple topics
- sorting
- mixed known/unknown responses
test: test_12_describe_multiple_topics.py
hints:
- Read every topic name from the request's `topics` compact array, skipping each entry's `TAG_BUFFER`.
- Sort the requested topic names alphabetically before building the response — real Kafka returns topics
  in sorted order.
ref_files:
- app/main.py
---

A single `DescribeTopicPartitions` request can ask about several topics at once — some
existing, some unknown.

## Your task

Read all requested topic names from the request, sort them alphabetically, and return an entry
for each one:

- Known topics return `error_code = 0`, their real `topic_id`, and all their partitions.
- Unknown topics return `error_code = 3`, all-zero `topic_id`, and an empty `partitions` array.

## Step by step

1. Loop `topic_count` times to collect each `name` (and skip its `TAG_BUFFER`).
2. Sort `requested.sort()`.
3. Emit `encode_compact_array_len(len(requested))` followed by each topic's encoded response.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Forgetting to sort topic names** — the request might send `["zeta", "missing", "alpha"]`
  and expect `["alpha", "missing", "zeta"]`.
- **Returning early on the first unknown topic** — continue encoding the remaining topics in
  the same response.

## Try it yourself

Run your server in terminal 1:

```bash
python -m app.main
```

In terminal 2, run this stage's test suite (connects to port `9092`):

```bash
python tester.py --only 12
python tester.py 12
```
