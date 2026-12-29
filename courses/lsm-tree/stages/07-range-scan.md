---
order: 7
id: range-scan
title: Range scan k-way merge
difficulty: hard
extension: base
estimate: 40
concepts:
  - k-way merge
  - heapq
  - range queries
  - tombstone shadowing
  - iterator streaming
test: test_07_range_scan.py
hints:
  - Give each sorted source a priority integer (`0` for Memtable, `1` for newest SSTable, `2` for
    next older, ...) and push `(key_bytes, priority, is_tombstone, val_bytes, iterator)` onto a
    `heapq` min-heap.
  - Track `last_key`: the first time a key is popped, it is guaranteed to be the newest version because
      `priority` breaks ties. Skip every subsequent entry with the same `key_bytes`.
  - Skip emitting the key if that winning newest entry is a tombstone. Use `iter_range(start_b,
    end_b)` with your sparse index so SSTable scans jump straight to the starting block and stop
    once `rec_key > end_b`.
ref_files:
  - app/main.py
check:
  question: During a k-way merge range scan across Memtable and multiple SSTables, which value wins on
    duplicate keys?
  options:
    - The oldest SSTable value
    - The newest layer’s entry (Memtable > newest SSTable > older SSTables), suppressing the key if
      it is a tombstone
    - Whichever value sorts first alphabetically
  answer: 1
  explanation: Higher recency shadows older writes and tombstones, ensuring scans reflect the exact
    latest logical state.
---

Point lookups are only half of a key-value store. Applications constantly need ordered
slices — "every event between `2026-01-01` and `2026-01-31`" or "all keys prefixed by
`user:`." Because the Memtable and every SSTable are sorted, you can answer range queries
efficiently with a **k-way merge**.

## Your task

Implement the `scan` subcommand:

```bash
python -m app.main <db_dir> scan <start> <end>
```

- Perform an **inclusive** lexicographical range scan: `start <= key <= end` (UTF-8 byte
  order).
- Merge the Memtable with **every** SSTable in `manifest.json`.
- When a key exists in multiple layers, the **newest** version wins (Memtable beats newest
  SSTable, which beats older SSTables).
- Exclude tombstoned keys (if the newest version of a key is a tombstone, it must not
  appear in output even if older SSTables still have a live value).
- Print one `key=value` line per live key in ascending sorted order.
- If no keys match (or if `start > end`), print nothing and exit with status `0`.

## What you need to know

A **min-heap (`heapq`)** merges `k` sorted streams of total size `M` in `O(M log k)` time
and `O(k)` memory — you never need to load all SSTables into RAM at once.

Ordering tuples in Python compares element by element:

```python
(key_bytes, priority, is_tombstone, val_bytes, iterator)
```

Because `priority` is strictly unique per layer (`0` = Memtable, `1` = newest SSTable,
`2` = next older, ...), Python never tries to compare `iterator` objects! Every time you
pop the minimum entry:

1. Advance its source iterator and push the next record (if any) back onto the heap.
2. If `key_bytes == last_key`, discard it — a newer layer already decided this key's fate.
3. Otherwise set `last_key = key_bytes`; if `is_tombstone` is false, yield `(key_bytes, val_bytes)`.

Bonus: in `SSTableReader.iter_range(start_b, end_b)`, call `_block_bounds(start_b)` to jump
straight into the sparse-index block containing `start_b` and break early when
`rk > end_b`.

## Step by step

1. Add `iter_range(start_key=None, end_key=None)` to `SSTableReader`, seeking with
   `_block_bounds(start_key)` when `start_key` is given and stopping at `rk > end_key`.
2. Write a shared `_kway_merge(sources, drop_tombstones)` generator using `heapq` — you will
   reuse this exact helper in Stage 8 compaction!
3. Build `mem_iter()` yielding sorted Memtable entries in `[start_b, end_b]`.
4. Pass `[mem_iter(), newest_sst.iter_range(...), ..., oldest_sst.iter_range(...)]` into
   `_kway_merge(..., drop_tombstones=True)`.
5. Print `f"{k}={v}"` for each returned pair.

## Try it yourself

```bash
python -m app.main /tmp/lsm-scan put k:10 old
python -m app.main /tmp/lsm-scan put k:20 keep
python -m app.main /tmp/lsm-scan flush
python -m app.main /tmp/lsm-scan put k:10 new
python -m app.main /tmp/lsm-scan delete k:20
python -m app.main /tmp/lsm-scan put k:30 mem
python -m app.main /tmp/lsm-scan scan k:05 k:25
# k:10=new
python -m app.main /tmp/lsm-scan scan k:05 k:99
# k:10=new
# k:30=mem
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Filtering out tombstones before merging** — if you drop tombstones inside each layer's
  iterator before the heap sees them, older live values leak through! Always filter
  tombstones **after** deduplicating by `key_bytes`.
- **Reversing the priority order** — oldest SSTable must have the *largest* priority number
  so newer layers pop first from the min-heap.
- **Exclusive upper bound (`< end`)** — `scan <start> <end>` is **inclusive** on both
  ends (`start <= key <= end`).
- **Comparing iterator objects inside `heapq`** — if two items ever tied on all preceding
  tuple fields, Python would raise `TypeError: '<' not supported between instances of
  'generator'`. Unique `priority` integers prevent ties completely.
