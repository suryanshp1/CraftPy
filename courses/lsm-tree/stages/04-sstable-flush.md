---
order: 4
id: sstable-flush
title: SSTable flush and manifest
difficulty: medium
extension: base
estimate: 35
concepts:
  - SSTables
  - manifest file
  - atomic rename
  - layered reads
test: test_04_sstable_flush.py
hints:
  - Write SSTables to a `.tmp` file, flush + `os.fsync()`, then `os.replace()` into `sst_NNNNNN.db`
    so a crash never leaves a half-written SSTable.
  - Update `manifest.json` atomically **before** truncating `wal.log` so durability is preserved if
    the process dies during a flush.
  - On `get(key)`, check the Memtable first, then iterate `reversed(self.manifest)` (newest SSTable
    to oldest) and stop as soon as you find the key (whether live value or tombstone).
ref_files:
  - app/main.py
check:
  question: Why are SSTables written sorted and immutable rather than updated in place?
  options:
    - Disks reject overwriting bytes
    - Immutability enables fast sequential writes, lock-free reads, binary search, and safe crash
      recovery via a manifest swap
    - Sorting removes the need for a WAL
  answer: 1
  explanation: Sorted immutable files eliminate random in-place disk seeks and make atomic visibility
    trivial via manifest updates.
---

An in-memory Memtable cannot grow forever. When it fills up, an LSM-Tree **flushes** it to
disk as a sorted, immutable **Sorted String Table (SSTable)**, records the new file in a
**manifest**, and clears the WAL to reclaim space.

## Your task

Implement the `flush` subcommand and update `get` to read across Memtable + SSTables:

```bash
python -m app.main <db_dir> flush
```

- If the Memtable is empty, print `EMPTY` and do **not** create an SSTable file.
- Otherwise, sort all Memtable entries (including tombstones!) in ascending UTF-8 key order
  and write them to a new immutable SSTable named `sst_NNNNNN.db` (e.g. `sst_000001.db`).
- Record the SSTable list (oldest → newest) and monotonically increasing `next_id` inside
  `manifest.json`.
- Only after the SSTable and `manifest.json` are durably written, truncate `wal.log` to 0
  bytes and clear the Memtable.
- Print the new SSTable filename (e.g. `sst_000001.db`).
- Update `get <key>` to search: Memtable → newest SSTable → ... → oldest SSTable. A
  tombstone found in the Memtable or a newer SSTable must immediately return `NOT_FOUND`
  without falling through to older SSTables.
- Update `stats` so `sstable_count` reflects `len(self.manifest)`.

## What you need to know

Design the self-describing binary SSTable layout now so Stages 5 and 6 slot right in:

```text
+-------------------------------------------------------+
| Header (8B): magic b"LSM1" (4B) | version=1 (uint32)  |
+-------------------------------------------------------+
| Data section (sorted ascending by key bytes)          |
|   key_len (u32) | val_len (u32) | is_tombstone (u8)   |
|   key_bytes     | val_bytes (empty if tombstone)      |
+-------------------------------------------------------+
| Sparse index section (Stage 5)                        |
+-------------------------------------------------------+
| Bloom filter section (Stage 6)                        |
+-------------------------------------------------------+
| Footer (28B): index_off (u64) | bloom_off (u64) |     |
|               record_count (u64) | magic b"LSM1" (4B) |
+-------------------------------------------------------+
```

The **flush crash-safety order** matters:

1. Write `sst_NNNNNN.db.tmp`, fsync, rename to `sst_NNNNNN.db`.
2. Write `manifest.json.tmp`, fsync, rename to `manifest.json`.
3. Truncate `wal.log` to 0 bytes and clear the Memtable.

If power fails after step 1, `manifest.json` doesn't list the orphan file and `wal.log`
still has all records. If power fails after step 2, the WAL replays idempotently on top of
the new SSTable.

## Step by step

1. Add `_load_manifest()` and `_save_manifest()` using `_atomic_write_json()`.
2. Write `write_sstable(path, entries)` writing header, sorted records, placeholder or full
   index/bloom sections, and the 28-byte footer.
3. Implement `flush()` following the 3-step crash-safe sequence.
4. Implement `SSTableReader` to verify header/footer magic and read records for a key.
5. Update `get()` to check `memtable` first, then `reversed(self.manifest)`.

## Try it yourself

```bash
python -m app.main /tmp/lsm-flush put alpha 1
python -m app.main /tmp/lsm-flush flush
# sst_000001.db
python -m app.main /tmp/lsm-flush put alpha 2
python -m app.main /tmp/lsm-flush flush
# sst_000002.db
python -m app.main /tmp/lsm-flush get alpha
# 2
python -m app.main /tmp/lsm-flush delete alpha
python -m app.main /tmp/lsm-flush get alpha
# NOT_FOUND
python -m app.main /tmp/lsm-flush flush
# sst_000003.db
python -m app.main /tmp/lsm-flush get alpha
# NOT_FOUND
python -m app.main /tmp/lsm-flush flush
# EMPTY
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Dropping tombstones during `flush`** — tombstones may only be discarded during
  compaction (Stage 8), once no older SSTable can hold an outdated value for that key.
- **Iterating `manifest` oldest → newest in `get`** — that returns stale values instead of
  the most recent write. Always scan `reversed(self.manifest)`.
- **Truncating `wal.log` before updating `manifest.json`** — that loses data on crash.
- **Creating `sst_000001.db` when the Memtable is empty** — return `EMPTY` immediately.
