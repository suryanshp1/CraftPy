"""Stage 4 — SSTable flush, manifest ordering, and layered reads."""

import json
from pathlib import Path

from harness import check, expect_eq
from lsm_helpers import delete, flush, get, put, stats


def test_flush_empty_memtable_returns_empty(tmp_path: Path):
    db = tmp_path / "db"
    expect_eq(flush(db), "EMPTY", "flushing empty memtable")
    expect_eq(stats(db)["sstable_count"], 0, "no SSTable created on empty flush")
    check(not list(db.glob("*.db")), "No .db files should exist after EMPTY flush.")


def test_flush_writes_sstable_updates_manifest_truncates_wal(tmp_path: Path):
    db = tmp_path / "db"
    put(db, "b", "2")
    put(db, "a", "1")
    sst = flush(db)
    check(sst.startswith("sst_") and sst.endswith(".db"), f"Expected sst_*.db filename, got {sst!r}")
    check((db / sst).exists(), f"Expected flushed file {sst} on disk.")
    expect_eq((db / "wal.log").stat().st_size, 0, "WAL truncated after flush")

    manifest = json.loads((db / "manifest.json").read_text(encoding="utf-8"))
    check(sst in manifest.get("sstables", []), f"Expected {sst} in manifest.json")

    st = stats(db)
    expect_eq(st["memtable_size"], 0, "memtable cleared after flush")
    expect_eq(st["sstable_count"], 1, "sstable_count after first flush")
    expect_eq(get(db, "a"), "1", "read flushed key a")
    expect_eq(get(db, "b"), "2", "read flushed key b")


def test_layered_precedence_and_tombstone_shadowing(tmp_path: Path):
    db = tmp_path / "db"
    put(db, "k", "old")
    put(db, "stay", "v1")
    put(db, "del_in_sst", "alive")
    put(db, "del_in_mem", "alive")
    flush(db)

    put(db, "k", "mid")
    delete(db, "del_in_sst")
    flush(db)

    # Now Memtable overrides SST2 which overrides SST1.
    expect_eq(get(db, "k"), "mid", "newer SSTable shadows older SSTable")
    expect_eq(get(db, "del_in_sst"), "NOT_FOUND", "tombstone in newer SSTable shadows older SSTable")
    expect_eq(get(db, "stay"), "v1", "fall through to oldest SSTable")

    put(db, "k", "mem")
    delete(db, "del_in_mem")
    expect_eq(get(db, "k"), "mem", "memtable shadows SSTables")
    expect_eq(get(db, "del_in_mem"), "NOT_FOUND", "memtable tombstone shadows SSTables")
    expect_eq(stats(db)["sstable_count"], 2, "two SSTables in manifest")
