"""Stage 6 — Embedded Bloom filters and persisted skip metrics."""

from pathlib import Path

from harness import check, expect_eq
from lsm_helpers import delete, flush, get, put, stats


def test_bloom_filter_zero_false_negatives_and_skips_missing(tmp_path: Path):
    db = tmp_path / "db"
    present = 120
    for i in range(present):
        put(db, f"item:{i:04d}", f"value:{i:04d}")
    flush(db)

    # Zero false negatives across every present key.
    for i in range(present):
        expect_eq(get(db, f"item:{i:04d}"), f"value:{i:04d}", f"present key item:{i:04d}")

    before = stats(db)
    missing_queries = 40
    for i in range(missing_queries):
        expect_eq(get(db, f"absent:{i:04d}"), "NOT_FOUND", f"absent key absent:{i:04d}")

    after = stats(db)
    skips = after["bloom_skips"] - before["bloom_skips"]
    reads = after["sstable_reads"] - before["sstable_reads"]
    check(
        skips >= int(missing_queries * 0.8),
        f"Expected Bloom filter to skip at least 80% of {missing_queries} missing lookups, got {skips} skips and {reads} reads.",
    )
    expect_eq(skips + reads, missing_queries, "every SSTable check is counted as either bloom_skip or sstable_read")


def test_bloom_includes_tombstones(tmp_path: Path):
    db = tmp_path / "db"
    for i in range(30):
        put(db, f"k:{i:02d}", "v1")
    flush(db)

    for i in range(0, 30, 3):
        delete(db, f"k:{i:02d}")
    flush(db)

    for i in range(30):
        expected = "NOT_FOUND" if i % 3 == 0 else "v1"
        expect_eq(get(db, f"k:{i:02d}"), expected, f"tombstone shadowing check for k:{i:02d}")


def test_memtable_hit_does_not_consult_bloom(tmp_path: Path):
    db = tmp_path / "db"
    put(db, "disk", "old")
    flush(db)
    put(db, "hot", "mem")

    before = stats(db)
    expect_eq(get(db, "hot"), "mem", "memtable hit")
    after = stats(db)
    expect_eq(after["bloom_skips"], before["bloom_skips"], "bloom_skips unchanged on memtable hit")
    expect_eq(after["sstable_reads"], before["sstable_reads"], "sstable_reads unchanged on memtable hit")
