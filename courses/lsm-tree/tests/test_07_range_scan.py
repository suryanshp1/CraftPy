"""Stage 7 — Inclusive lexicographical range scan via k-way merge."""

from pathlib import Path

from harness import expect_eq
from lsm_helpers import delete, flush, put, scan


def test_range_scan_merges_layers_and_respects_tombstones(tmp_path: Path):
    db = tmp_path / "db"
    put(db, "k:01", "a")
    put(db, "k:02", "b_old")
    put(db, "k:03", "c_deleted_in_sst")
    put(db, "k:05", "e_old")
    flush(db)

    put(db, "k:02", "b_sst2")
    delete(db, "k:03")
    put(db, "k:04", "d_sst2")
    put(db, "k:06", "f_deleted_in_mem")
    flush(db)

    put(db, "k:05", "e_mem")
    delete(db, "k:06")
    put(db, "k:07", "g_mem")

    expect_eq(
        scan(db, "k:01", "k:07"),
        ["k:01=a", "k:02=b_sst2", "k:04=d_sst2", "k:05=e_mem", "k:07=g_mem"],
        "inclusive full range scan across Memtable + 2 SSTables",
    )
    expect_eq(
        scan(db, "k:02", "k:05"),
        ["k:02=b_sst2", "k:04=d_sst2", "k:05=e_mem"],
        "sub-range scan with inclusive bounds",
    )


def test_range_scan_empty_and_inverted_bounds(tmp_path: Path):
    db = tmp_path / "db"
    expect_eq(scan(db, "a", "z"), [], "scan on empty DB")

    put(db, "m:1", "1")
    put(db, "m:2", "2")
    flush(db)

    expect_eq(scan(db, "a", "l"), [], "scan before all keys")
    expect_eq(scan(db, "n", "z"), [], "scan after all keys")
    expect_eq(scan(db, "m:2", "m:1"), [], "inverted range returns empty")
    expect_eq(scan(db, "m:1", "m:1"), ["m:1=1"], "single-key inclusive range")
