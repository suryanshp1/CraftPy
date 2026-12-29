---
order: 3
id: wal-crc32-recovery
title: WAL CRC32 recovery
difficulty: medium
extension: base
estimate: 30
concepts:
- binary framing
- CRC32 checksums
- crash recovery
- observability stats
test: test_03_wal_crc32_recovery.py
hints:
- Frame every WAL record with `struct.Struct(">II").pack(len(payload), zlib.crc32(payload) & 0xFFFFFFFF)` followed immediately by `payload`.
- On truncated headers (`remaining < 8`) or truncated payloads (`pos + 8 + length > total`), increment `wal_corrupt_records` and `break`.
- On a CRC32 mismatch inside a complete frame, increment `wal_corrupt_records`, advance `pos` past `8 + length`, and `continue` so valid records written after the bad frame are still recovered.
ref_files:
- app/main.py
check:
  question: What should WAL replay do when a complete frame has a valid length header but a failing CRC32 checksum?
  options:
  - Crash immediately and delete the entire database directory
  - Increment `wal_corrupt_records`, skip that frame by advancing past `8 + length`, and continue replaying subsequent frames
  - Apply the corrupted payload anyway to avoid data loss
  answer: 1
  explanation: Never apply corrupt data. Skipping the damaged frame preserves both valid records before it and valid records framed after it, while exposing the corruption count via `stats`.
---

Power cuts and disk bit-rot happen. If a process dies halfway through appending a record to
`wal.log`, the database must still restart cleanly, keep every uncorrupted write, and report
that damaged records were encountered.

## Your task

Enforce binary CRC32 framing on `wal.log`, implement crash-safe replay, and add the `stats`
subcommand:

```bash
python -m app.main <db_dir> stats
```

WAL frame layout (big-endian unsigned 32-bit integers):

```text
[4B payload_len (uint32 BE)][4B crc32 (uint32 BE)][payload (payload_len bytes)]
```

`stats` must print a single JSON object containing all six engine counters:

```json
{
  "memtable_size": 0,
  "sstable_count": 0,
  "wal_corrupt_records": 0,
  "bloom_skips": 0,
  "sstable_reads": 0,
  "keys_indexed": 0
}
```

Recovery requirements:

1. **Truncated tail header** (fewer than 8 bytes remaining) — increment
   `wal_corrupt_records` and stop replaying.
2. **Truncated tail payload** (`pos + 8 + payload_len > len(data)`) — increment
   `wal_corrupt_records` and stop replaying.
3. **Zero-length frame** (`payload_len == 0`) — increment `wal_corrupt_records`, advance 8
   bytes, and keep scanning.
4. **CRC32 mismatch** (bit flip in payload or checksum field) — increment
   `wal_corrupt_records`, skip `8 + payload_len` bytes, and continue replaying later valid
   frames.
5. **Malformed payload** (valid CRC32, but invalid UTF-8, invalid JSON, or unknown `op`) —
   increment `wal_corrupt_records` and continue.

## What you need to know

`zlib.crc32(data)` returns an unsigned 32-bit integer in Python 3, though masking with
`& 0xFFFFFFFF` is good practice for portability across versions and implementations.

```python
WAL_FRAME_HEADER = struct.Struct(">II")
crc = zlib.crc32(payload) & 0xFFFFFFFF
frame = WAL_FRAME_HEADER.pack(len(payload), crc) + payload
```

Notice the asymmetry between **truncation** and **bit flip**: a truncated frame cannot tell
you where the next frame starts, so you stop at the tail. A bit-flipped payload with an
intact length header still tells you the exact boundary of the frame, so you safely skip it
and rescue every valid record that follows.

## Step by step

1. Track `self.wal_corrupt_records = 0` on `LSMTree`.
2. In `_replay_wal()`, read `wal.log` bytes and loop with an offset `pos` until `pos >= len(data)`.
3. Validate remaining header bytes, `length == 0`, payload bounds, `crc32`, UTF-8 decoding,
   JSON parsing, and `op` (`"PUT"` or `"DEL"`).
4. Increment `self.wal_corrupt_records` on each failure case instead of raising an exception.
5. Implement `stats()` returning the six-key dictionary and print `json.dumps(engine.stats())`
   for the `stats` command.

## Try it yourself

```bash
python -m app.main /tmp/lsm-wal put a 1
python -m app.main /tmp/lsm-wal put b 2
python -c 'p="/tmp/lsm-wal/wal.log"; open(p,"ab").write(b"\x00\x00\x00\x10\xde\xad")'
python -m app.main /tmp/lsm-wal get a
# 1
python -m app.main /tmp/lsm-wal stats
# {"memtable_size": 2, "sstable_count": 0, "wal_corrupt_records": 1, "bloom_skips": 0, "sstable_reads": 0, "keys_indexed": 0}
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using signed or little-endian packing (`"<ii"`)** — the contract specifies big-endian
  unsigned integers (`">II"`).
- **Forgetting `& 0xFFFFFFFF` or comparing hex strings instead of integers** — pack and
  compare the raw 32-bit unsigned integer checksum.
- **Breaking out of the replay loop on a CRC mismatch** — that drops valid records written
  after the corrupted middle record. Use `continue` after advancing `pos`.
- **Crashing with `json.JSONDecodeError` or `struct.error`** — validate bounds before
  unpacking or slicing.
