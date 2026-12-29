"""Stage 3 — Binary WAL framing, CRC32 validation, and crash recovery."""

from pathlib import Path

from harness import check, expect_eq
from lsm_helpers import get, put, stats, wal_frame_offsets

REQUIRED_STATS_KEYS = {
    "memtable_size",
    "sstable_count",
    "wal_corrupt_records",
    "bloom_skips",
    "sstable_reads",
    "keys_indexed",
}


def test_stats_schema_clean_wal(tmp_path: Path):
    db = tmp_path / "db"
    put(db, "a", "1")
    put(db, "b", "2")
    st = stats(db)
    check(REQUIRED_STATS_KEYS.issubset(st.keys()), f"stats missing keys: {REQUIRED_STATS_KEYS - set(st.keys())}")
    expect_eq(st["memtable_size"], 2, "memtable_size")
    expect_eq(st["sstable_count"], 0, "sstable_count")
    expect_eq(st["wal_corrupt_records"], 0, "wal_corrupt_records on clean WAL")


def test_truncated_tail_record_recovered(tmp_path: Path):
    db = tmp_path / "db"
    put(db, "k1", "v1")
    put(db, "k2", "v2")
    put(db, "k3", "v3")

    wal = db / "wal.log"
    raw = wal.read_bytes()
    frames = wal_frame_offsets(raw)
    expect_eq(len(frames), 3, "expected 3 binary length-prefixed WAL frames")

    # Truncate the last record mid-payload.
    wal.write_bytes(raw[:-4])

    expect_eq(get(db, "k1"), "v1", "k1 preserved")
    expect_eq(get(db, "k2"), "v2", "k2 preserved")
    expect_eq(get(db, "k3"), "NOT_FOUND", "truncated k3 skipped")
    st = stats(db)
    expect_eq(st["wal_corrupt_records"], 1, "wal_corrupt_records after tail truncation")


def test_trailing_partial_header_recovered(tmp_path: Path):
    db = tmp_path / "db"
    put(db, "alpha", "ok")
    wal = db / "wal.log"
    wal.write_bytes(wal.read_bytes() + b"\x00\x00\x00\x10\xde")

    expect_eq(get(db, "alpha"), "ok", "alpha preserved")
    expect_eq(stats(db)["wal_corrupt_records"], 1, "short trailing header counted")


def test_bitflip_middle_record_skips_only_bad_frame(tmp_path: Path):
    db = tmp_path / "db"
    put(db, "first", "one")
    put(db, "second", "two")
    put(db, "third", "three")

    wal = db / "wal.log"
    data = bytearray(wal.read_bytes())
    frames = wal_frame_offsets(bytes(data))
    expect_eq(len(frames), 3, "expected 3 WAL frames")

    # Flip one bit inside the second frame's payload (leaving length header intact).
    mid_off, _mid_len = frames[1]
    data[mid_off + 8 + 1] ^= 0x01
    wal.write_bytes(bytes(data))

    expect_eq(get(db, "first"), "one", "first valid record recovered")
    expect_eq(get(db, "second"), "NOT_FOUND", "corrupted middle record skipped")
    expect_eq(get(db, "third"), "three", "third valid record after corruption recovered")
    expect_eq(stats(db)["wal_corrupt_records"], 1, "wal_corrupt_records for single bit flip")
