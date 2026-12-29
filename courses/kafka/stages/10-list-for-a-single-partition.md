---
order: 10
id: list-for-a-single-partition
title: List for a single partition
difficulty: hard
extension: listing-partitions
estimate: 60
concepts:
- KRaft
- RecordBatch v2
- varint
- zigzag
- TopicRecord
- PartitionRecord
- server.properties
test: test_10_describe_single_partition.py
hints:
- Read the `server.properties` path from `sys.argv` (or `argparse`) and extract the value of `log.dirs=`.
- KRaft metadata lives at `<log_dir>/__cluster_metadata-0/00000000000000000000.log` as a sequence of RecordBatch
  v2 frames.
- 'Record length, key length, and value length inside a Record are **signed zigzag varints**: `(u >> 1)
  ^ -(u & 1)`.'
- Skip metadata record types you don't need (like `FeatureLevelRecord`, type `12`). Extract `TopicRecord`
  (type `2`) and `PartitionRecord` (type `3`).
ref_files:
- app/main.py
---

Modern Kafka stores cluster metadata (topics, UUIDs, partition leaders, replicas, ISR) in a
special internal KRaft log topic: `__cluster_metadata-0`.

## Your task

1. Accept a `server.properties` file path argument (e.g. `python -m app.main /path/to/server.properties`) and read its `log.dirs=` setting (also optionally support `--log-dir`).
2. Parse `<log_dir>/__cluster_metadata-0/00000000000000000000.log`.
3. In `DescribeTopicPartitions`, return the real `topic_id` and partition metadata for a known
   topic with a single partition.

## RecordBatch v2 Layout

```
baseOffset            INT64   (8 bytes)
batchLength           INT32   (4 bytes) — bytes remaining in this batch
partitionLeaderEpoch  INT32   (4 bytes)
magic                 INT8    (1 byte, always 2)
crc                   UINT32  (4 bytes)
attributes            INT16   (2 bytes)
lastOffsetDelta       INT32   (4 bytes)
baseTimestamp         INT64   (8 bytes)
maxTimestamp          INT64   (8 bytes)
producerId            INT64   (8 bytes)
producerEpoch         INT16   (2 bytes)
baseSequence          INT32   (4 bytes)
recordsCount          INT32   (4 bytes)
records               [Record] * recordsCount
```

Notice the fixed header after `batchLength` is exactly **49 bytes**.

## Record Layout

```
length          VARINT (zigzag)
attributes      INT8
timestampDelta  VARINT (zigzag)
offsetDelta     VARINT (zigzag)
keyLength       VARINT (zigzag, -1 if null)
key             bytes (if keyLength > 0)
valueLength     VARINT (zigzag, -1 if null)
value           bytes (if valueLength > 0)
headersCount    UNSIGNED_VARINT
```

## Metadata Record Value Payloads

Every value begins with `frame_version (INT8)`, `record_type (INT8)`, `version (INT8)`:

- **`TopicRecord` (type `2`)**:
  - `name`: `COMPACT_STRING`
  - `topic_id`: `UUID` (16 bytes)
- **`PartitionRecord` (type `3`)**:
  - `partition_id`: `INT32`
  - `topic_id`: `UUID` (16 bytes)
  - `replicas`: `COMPACT_ARRAY` of `INT32`
  - `isr`: `COMPACT_ARRAY` of `INT32`
  - `removing_replicas`: `COMPACT_ARRAY` of `INT32`
  - `adding_replicas`: `COMPACT_ARRAY` of `INT32`
  - `leader_id`: `INT32`
  - `leader_epoch`: `INT32`
  - `partition_epoch`: `INT32`
  - (if `version >= 1`): `directories`: `COMPACT_ARRAY` of `UUID`

## Partition Response Entry

```
error_code                 INT16  (0)
partition_index            INT32
leader_id                  INT32
leader_epoch               INT32
replica_nodes              COMPACT_ARRAY(INT32)
isr_nodes                  COMPACT_ARRAY(INT32)
eligible_leader_replicas   COMPACT_ARRAY(INT32)  (empty: 0x01)
last_known_elr             COMPACT_ARRAY(INT32)  (empty: 0x01)
offline_replicas           COMPACT_ARRAY(INT32)  (empty: 0x01)
tag_buffer                 0x00
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using unsigned varint for `length` / `keyLength` / `valueLength`** — these are **zigzag
  signed** varints. Without zigzag decoding, `keyLength = -1` (`0x01`) reads as `+1`!
- **Assuming the first record is always a `TopicRecord`** — real KRaft logs start with
  `FeatureLevelRecord` (type `12`). Check `record_type` and skip unknown types using `rec_end`.

## Try it yourself

Run your server in terminal 1:

```bash
python -m app.main
```

In terminal 2, run this stage's test suite (connects to port `9092`):

```bash
python tester.py --only 10
python tester.py 10
```
