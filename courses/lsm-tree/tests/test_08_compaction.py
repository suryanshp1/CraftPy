"""Stage 8 — SSTable compaction, tombstone GC, and disk cleanup."""

from pathlib import Path

from harness import check, expect_eq
from lsm_helpers import compact, delete, flush, get, put, scan, stats


def test_compact_noop_when_fewer_than_two_sstables(tmp_path: Path):
    db = tmp_path / "db"
    expect_eq(compact(db), "NOOP", "compact with 0 SSTables")

    put(db, "only", "1")
    flush(db)
    expect_eq(compact(db), "NOOP", "compact with 1 SSTable")
    expect_eq(stats(db)["sstable_count"], 1, "single SSTable untouched")


def test_compact_merges_multiple_sstables_drops_tombstones_and_old_files(tmp_path: Path):
    db = tmp_path / "db"

    # SST 1
    for i in range(10):
        put(db, f"k:{i:02d}", f"v1:{i}")
    sst1 = flush(db)

    # SST 2 — overwrite evens, delete 1, 3, 5
    for i in range(0, 10, 2):
        put(db, f"k:{i:02d}", f"v2:{i}")
    for i in (1, 3, 5):
        delete(db, f"k:{i:02d}")
    sst2 = flush(db)

    # SST 3 — resurrect 3, add 10, delete 8
    put(db, "k:03", "resurrected")
    put(db, "k:10", "ten")
    delete(db, "k:08")
    sst3 = flush(db)

    # Memtable — leave untouched by compaction (including tombstone shadowing k:02).
    put(db, "k:99", "mem-live")
    delete(db, "k:02")

    new_sst = compact(db)
    check(new_sst.startswith("sst_") and new_sst.endswith(".db"), f"Expected new sst_*.db, got {new_sst!r}")
    check(new_sst not in {sst1, sst2, sst3}, "Compacted SSTable must use a new filename")

    for old in (sst1, sst2, sst3):
        check(not (db / old).exists(), f"Old SSTable {old} should be deleted after compaction")
    check((db / new_sst).exists(), f"Compacted SSTable {new_sst} must exist on disk")

    db_files = sorted(p.name for p in db.glob("*.db"))
    expect_eq(db_files, [new_sst], "only compacted SSTable remains on disk")

    st = stats(db)
    expect_eq(st["sstable_count"], 1, "sstable_count shrunk to 1")
    expect_eq(st["memtable_size"], 2, "memtable untouched by compaction")

    # Verify point lookups and range scan across compacted SSTable + Memtable.
    expect_eq(get(db, "k:00"), "v2:0", "overwritten live key preserved")
    expect_eq(get(db, "k:01"), "NOT_FOUND", "deleted key stays deleted")
    expect_eq(get(db, "k:02"), "NOT_FOUND", "memtable tombstone still shadows compacted SSTable")
    expect_eq(get(db, "k:03"), "resurrected", "resurrected key preserved")
    expect_eq(get(db, "k:08"), "NOT_FOUND", "later SSTable delete dropped")
    expect_eq(get(db, "k:10"), "ten", "newest SSTable key preserved")
    expect_eq(get(db, "k:99"), "mem-live", "memtable write preserved")

    expect_eq(
        scan(db, "k:00", "k:99"),
        [
            "k:00=v2:0",
            "k:03=resurrected",
            "k:04=v2:4",
            "k:06=v2:6",
            "k:07=v1:7",
            "k:09=v1:9",
            "k:10=ten",
            "k:99=mem-live",
        ],
        "scan matches expected live view after compaction",
    )

    # Next flush after compaction must still produce a distinct SSTable filename.
    sst_after = flush(db)
    check(sst_after != new_sst, "flush after compaction must not overwrite compacted SSTable")
    expect_eq(stats(db)["sstable_count"], 2, "sstable_count after post-compaction flush")
    expect_eq(get(db, "k:02"), "NOT_FOUND", "flushed tombstone still shadows compacted SSTable")
    expect_eq(get(db, "k:99"), "mem-live", "flushed memtable key readable")
