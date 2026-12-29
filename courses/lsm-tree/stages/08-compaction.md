---
order: 8
id: compaction
title: SSTable compaction
difficulty: hard
extension: base
estimate: 40
concepts:
- compaction
- space amplification
- read amplification
- tombstone garbage collection
- atomic manifest swap
test: test_08_compaction.py
hints:
- Reuse `_kway_merge(sources, drop_tombstones=True)` across `reversed(self.manifest)` — excluding the Memtable so uncommitted WAL writes stay separate.
- Write the merged records to a brand-new SSTable `sst_NNNNNN.db` (using `self.next_id` so filenames never collide), atomically swap `manifest.json` to `[new_name]`, and only **then** unlink the old `.db` files.
- If fewer than 2 SSTables exist in `self.manifest`, print `NOOP` without creating or deleting any files.
ref_files:
- app/main.py
check:
  question: Why is it safe to drop tombstones during full compaction across all SSTables?
  options:
  - Because Memtable entries are automatically deleted during compaction
  - Because no older SSTable remains below the merged output that could resurrect an overwritten value
  answer: 1
  explanation: When all SSTables are merged into one bottom-most table, no older SSTable exists underneath it. Any newer Memtable mutation stays separate above it and remains unaffected.
---

Every flush adds another SSTable. Over time, overwritten values and tombstones waste disk
space (**space amplification**) and force `get` and `scan` to check more files (**read
amplification**). **Compaction** merges overlapping SSTables into a single clean file,
discarding dead versions and tombstones.

## Your task

Implement the `compact` subcommand:

```bash
python -m app.main <db_dir> compact
```

- Compact **SSTables only** — leave the Memtable and `wal.log` completely untouched.
- If `manifest.json` has fewer than 2 SSTables (`0` or `1`), print `NOOP` and make no
  changes on disk.
- If `manifest.json` has 2 or more SSTables:
  1. Perform a k-way merge across all SSTables (newest → oldest), keeping only the newest
     version of each key and **dropping all tombstones**.
  2. Write the merged sorted entries to a new immutable SSTable `sst_NNNNNN.db` (with a
     fresh sparse index and Bloom filter) using the monotonically increasing `next_id`.
  3. Atomically update `manifest.json` to contain only `[new_name]` (and incremented
     `next_id`).
  4. Delete all old compacted `.db` files from `<db_dir>`.
  5. Print `new_name` (e.g. `sst_000004.db`) to `stdout`.
- After compaction, `stats.sstable_count` must be `1`, all live keys must still be
  returned accurately by `get` and `scan`, and live Memtable writes (including Memtable
  tombstones shadowing compacted keys) must still win.

## What you need to know

Compaction is the mirror image of flushing: **write first, swap manifest, unlink last**.

```text
Before compact:
  Memtable: { "z": "live-mem", "b": TOMBSTONE }
  manifest: ["sst_000001.db", "sst_000002.db", "sst_000003.db"]

After compact:
  Memtable: { "z": "live-mem", "b": TOMBSTONE }   (untouched!)
  manifest: ["sst_000004.db"]                     (merged + deduplicated, tombstones dropped)
  disk:     sst_000001..000003.db deleted!
```

Because `compact` uses `next_id` (rather than reusing `sst_000001.db`), the new SSTable
never overwrites an existing file that a concurrent reader might still be reading. And
because `manifest.json` is swapped atomically with `os.replace`, a crash mid-compaction
leaves the old SSTables completely intact and usable on restart.

Rebuilding the Bloom filter and sparse index on the compacted output also shrinks both
metadata structures to match only the remaining live keys — speeding up future lookups.

## Step by step

1. Check `if len(self.manifest) < 2: return None` (CLI prints `NOOP`).
2. Save `old_names = list(self.manifest)`.
3. Build `sources = [SSTableReader(self.db_dir / name).iter_range() for name in reversed(old_names)]`.
4. Materialize `merged = list(self._kway_merge(sources, drop_tombstones=True))`.
5. Call `new_name = self._next_sstable_name()` and `write_sstable(self.db_dir / new_name, merged)`.
6. Set `self.manifest = [new_name]`, call `self._save_manifest()`.
7. Unlink each file in `old_names` with `try/except FileNotFoundError` and return `new_name`.

## Try it yourself

```bash
python -m app.main /tmp/lsm-cmp put a 1 && python -m app.main /tmp/lsm-cmp put b 2 && python -m app.main /tmp/lsm-cmp flush
python -m app.main /tmp/lsm-cmp put a 10 && python -m app.main /tmp/lsm-cmp delete b && python -m app.main /tmp/lsm-cmp flush
python -m app.main /tmp/lsm-cmp compact
# sst_000003.db
python -m app.main /tmp/lsm-cmp stats
# sstable_count: 1
python -m app.main /tmp/lsm-cmp scan a z
# a=10
ls /tmp/lsm-cmp/*.db
# /tmp/lsm-cmp/sst_000003.db
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Deleting old SSTables before updating `manifest.json`** — a crash in between leaves
  `manifest.json` pointing to missing files.
- **Reusing `sst_000001.db` as the output filename** — that overwrites a live input file
  before compaction finishes. Always allocate a fresh `next_id`.
- **Folding the Memtable into compaction** — keep Memtable and `wal.log` untouched; only
  SSTables are compacted.
- **Keeping tombstones in the compacted SSTable** — dead keys should be reclaimed when no
  older SSTable remains underneath.
