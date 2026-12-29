---
order: 6
id: bloom-filter
title: Bloom filter skips
difficulty: medium
extension: base
estimate: 35
concepts:
- Bloom filter
- double hashing
- blake2b
- false positives vs false negatives
- persisted metrics
test: test_06_bloom_filter.py
hints:
- Compute optimal bitset size `m = ceil(-n * ln(p) / ln(2)^2)` (rounded up to a multiple of 8, minimum 64 bits) and hash count `k = max(1, min(10, round((m / n) * ln(2))))`.
- Derive two 64-bit hashes from one `hashlib.blake2b(key, digest_size=16).digest()` call using `struct.unpack("<QQ", digest)`, force `h2 |= 1`, and probe `(h1 + i * h2) % m` for `i in range(k)`.
- Persist `bloom_skips` and `sstable_reads` in `metrics.json` inside `<db_dir>` so counters accumulate across separate CLI invocations and show up accurately in `stats`.
ref_files:
- app/main.py
check:
  question: What is the core guarantee of a Bloom filter during an SSTable lookup?
  options:
  - Zero false positives and occasional false negatives
  - Zero false negatives (if it says absent, the key is guaranteed absent), with a small tunable false-positive rate
  - It stores full key strings in compressed form
  answer: 1
  explanation: A Bloom filter can mistakenly say a missing key "might exist" (causing one extra block read), but it can never miss a key that was actually inserted.
---

A sparse index makes hitting an existing key fast, yet querying a **missing** key still
touches every single SSTable on disk. A **Bloom filter** eliminates almost all of those
wasted reads using just a few bits per key.

## Your task

Embed a Bloom filter inside every SSTable and check it before seeking into the sparse
index or data section during `get`:

- Build a `BloomFilter` from all keys in the SSTable (including tombstoned keys, because a
  tombstone must still be found to shadow older SSTables!).
- Serialize the Bloom filter section starting at `bloom_offset` (from the 28-byte footer):
  ```text
  num_bits:   uint32 BE
  num_hashes: uint32 BE
  bitset_len: uint32 BE
  bitset:     bitset_len bytes
  ```
- During `get <key>`, for each SSTable checked (after missing the Memtable):
  - If `not bloom.might_contain(key_bytes)`: increment `bloom_skips` and skip reading the
    sparse index and data block.
  - Otherwise: increment `sstable_reads` and perform the sparse-index block lookup.
- Persist `bloom_skips` and `sstable_reads` in `metrics.json` inside `<db_dir>` (atomic
  write via `.tmp` + `os.replace`) so `stats` reports accurate totals across CLI calls.
- Never produce a false negative across any present key (live or tombstoned).

## What you need to know

For target false-positive probability `p = 0.01` (1%) and `n` keys:

- **Bit count**: `m = -n * ln(p) / (ln(2) ** 2)` (~9.6 bits per key at 1% FP).
- **Hash count**: `k = (m / n) * ln(2)` (~7 hashes at 1% FP).

Instead of running 7 separate cryptographic hashes, **Kirsch-Mitzenmacher double hashing**
generates all `k` bit positions from one `blake2b` digest:

```python
digest = hashlib.blake2b(key, digest_size=16).digest()
h1, h2 = struct.unpack("<QQ", digest)
h2 |= 1
for i in range(num_hashes):
    bit = (h1 + i * h2) % num_bits
```

Note why tombstones **must** be added to the Bloom filter: if a newer SSTable holds a
tombstone for `k` and its Bloom filter omitted `k`, `get k` would skip the tombstone and
wrongly return an older value from an older SSTable.

## Step by step

1. Implement `BloomFilter` with `build()`, `add()`, `might_contain()`, `to_bytes()`, and
   `from_bytes()` using `struct.Struct(">III")`.
2. Write the serialized Bloom filter at `bloom_offset` inside `write_sstable()`.
3. Add `load_bloom()` on `SSTableReader`.
4. Add `_load_metrics()` and `_save_metrics()` storing `{"bloom_skips": ..., "sstable_reads": ...}`
   in `metrics.json`. Only rewrite the file when counters changed.
5. In `get()`, test `reader.load_bloom().might_contain(key_b)` before calling
   `reader.get_in_block(key_b)`, updating the counters and saving via `finally`.

## Try it yourself

```bash
for i in $(seq -w 1 50); do python -m app.main /tmp/lsm-bf put "item:$i" "val:$i" > /dev/null; done
python -m app.main /tmp/lsm-bf flush
for i in $(seq 1 20); do python -m app.main /tmp/lsm-bf get "missing:$i" > /dev/null; done
python -m app.main /tmp/lsm-bf stats
# bloom_skips should be 19 or 20, sstable_reads should be 0 or 1
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Omitting tombstones from the Bloom filter** — that causes `get` to skip the tombstone
  and resurrect deleted values from older SSTables.
- **Keeping `bloom_skips` only in memory** — each CLI command runs in its own process, so
  `stats` would always print `0` unless you persist counters to `metrics.json`.
- **Using Python's built-in `hash()`** — Python randomizes `hash()` per process via
  `PYTHONHASHSEED`. Always use a deterministic hash like `hashlib.blake2b`.
- **Incrementing `bloom_skips` when the key was found in the Memtable** — Memtable hits
  never consult any SSTable.
