---
order: 5
id: sparse-index
title: Sparse index lookup
difficulty: medium
extension: base
estimate: 30
concepts:
- sparse index
- binary search
- bisect_right
- bounded block scan
test: test_05_sparse_index.py
hints:
- While writing the data section in `write_sstable()`, capture `(key_bytes, file_offset)` whenever `idx % 4 == 0` (always including index `0`).
- Use `pos = bisect.bisect_right(keys, key_b) - 1` (clamped to `>= 0`) to locate the sparse-index block whose start key is `<= key_b`.
- Read only from `offsets[pos]` up to `offsets[pos + 1]` (or `index_offset` for the final block), stopping early as soon as `record_key > key_b`.
ref_files:
- app/main.py
check:
  question: Why does an SSTable store a sparse index (every N keys) instead of indexing every single key?
  options:
  - Because binary search only works on sparse arrays
  - Because keys are already sorted on disk, a sparse index shrinks RAM/index overhead by N× while still bounding every lookup to at most N sequential records
  answer: 1
  explanation: Sorted layout lets you jump straight to the right block start offset and scan at most N records sequentially — trading a tiny scan for dramatically smaller index memory.
---

Linearly scanning an SSTable on every `get` turns point lookups into `O(N)` disk I/O.
Because SSTable records are already sorted by key, we can attach a compact **sparse
index** that records the byte offset of every `STRIDE`-th key (here, every `4` keys).

## Your task

Add a sparse index section to every SSTable written by `flush`, use it to narrow `get`
reads, and report indexed entries in `stats`:

- Record `(key_bytes, byte_offset)` for every 4th entry (`idx % 4 == 0`) while writing the
  data section.
- Serialize the sparse index section starting at `index_offset` (recorded in the 28-byte
  footer):
  ```text
  entry_count: uint32 BE
  Repeated entry_count times:
    key_len:   uint32 BE
    offset:    uint64 BE   (absolute byte offset of record in SSTable)
    key_bytes: UTF-8 bytes
  ```
- In `SSTableReader.get_in_block(key_b)`, binary-search the sparse index keys to find the
  single block `[start_offset, end_offset)` that could contain `key_b`, seek directly to
  `start_offset`, and scan only within that block.
- Update `stats` so `keys_indexed` returns the total number of sparse-index entries across
  all active SSTables in `manifest.json`.

## What you need to know

`bisect.bisect_right(keys, target) - 1` finds the rightmost index key `<= target`:

Suppose `keys = [b"k000", b"k004", b"k008", b"k012"]`:

- Searching `b"k006"` → `bisect_right` returns `2` → `pos = 1` → block `[offset(k004), offset(k008))`.
- Searching `b"k004"` → `bisect_right` returns `2` → `pos = 1` → block `[offset(k004), offset(k008))`.
- Searching `b"k015"` → `bisect_right` returns `4` → `pos = 3` → block `[offset(k012), index_offset)`.
- Searching `b"aaa"` (smaller than `k000`) → `pos = -1`, clamped to `0` → stops immediately when `k000 > aaa`.

Notice that with 200 keys and `STRIDE = 4`, the sparse index contains `50` entries (`ceil(200 / 4)`),
and any lookup inspects at most `4` records instead of `200`.

## Step by step

1. Define `SPARSE_INDEX_STRIDE = 4`, `SST_INDEX_COUNT = struct.Struct(">I")`, and
   `SST_INDEX_ENTRY = struct.Struct(">IQ")`.
2. In `write_sstable()`, capture `offset = f.tell()` before each record header; append
   `(key_b, offset)` when `idx % stride == 0`; write the index section at `index_offset`.
3. In `SSTableReader`, implement `load_sparse_index()` and `_block_bounds(key_b)`.
4. Implement `get_in_block(key_b)` using `f.seek(start)` and terminating at `f.tell() >= end`
   or `rk > key_b`. Skip non-matching value payloads with `f.seek(vlen, os.SEEK_CUR)`.
5. In `stats()`, sum `reader.index_entry_count()` across every SSTable in `self.manifest`.

## Try it yourself

```bash
for i in $(seq -w 1 20); do python -m app.main /tmp/lsm-idx put "k$i" "v$i" > /dev/null; done
python -m app.main /tmp/lsm-idx flush
# sst_000001.db
python -m app.main /tmp/lsm-idx get k017
# v017
python -m app.main /tmp/lsm-idx stats
# {"memtable_size": 0, "sstable_count": 1, "wal_corrupt_records": 0, "bloom_skips": 0, "sstable_reads": 1, "keys_indexed": 5}
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using `bisect_left` instead of `bisect_right - 1`** — `bisect_left` lands one block
  too late when the target falls strictly between two index keys.
- **Forgetting to save `offset = f.tell()` before writing the record header** — saving it
  after writing points into the middle of the record and corrupts parsing.
- **Scanning past `end_offset`** — once you reach the start of the next block, the key is
  definitely absent from this SSTable.
- **Hardcoding `keys_indexed` to `0` or total key count** — report the actual sparse-index
  entry count read from the SSTable files.
