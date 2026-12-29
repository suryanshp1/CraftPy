"""Stage 5 — Sparse index binary search inside SSTables."""

from pathlib import Path

from harness import check, expect_eq
from lsm_helpers import flush, get, put, stats


def test_sparse_index_keys_indexed_and_exact_lookups(tmp_path: Path):
    db = tmp_path / "db"
    total = 200
    for i in range(total):
        put(db, f"key:{i:04d}", f"val:{i:04d}")
    flush(db)

    st = stats(db)
    expect_eq(st["sstable_count"], 1, "sstable_count")
    check(
        0 < st["keys_indexed"] < total,
        f"Expected sparse index count strictly between 0 and {total}, got {st['keys_indexed']}",
    )
    expect_eq(st["keys_indexed"], total // 4, "sparse index entries for 200 keys with stride 4")

    # Check start, middle, block boundaries, and end keys.
    for i in (0, 1, 3, 4, 5, 99, 100, 155, 198, 199):
        expect_eq(get(db, f"key:{i:04d}"), f"val:{i:04d}", f"lookup key:{i:04d}")

    # Out-of-bounds and in-gap missing keys.
    expect_eq(get(db, "aaa:0000"), "NOT_FOUND", "key smaller than first index entry")
    expect_eq(get(db, "key:0050x"), "NOT_FOUND", "missing key inside an existing block")
    expect_eq(get(db, "zzz:9999"), "NOT_FOUND", "key larger than last index entry")


def test_keys_indexed_sums_across_sstables(tmp_path: Path):
    db = tmp_path / "db"
    for i in range(12):
        put(db, f"a:{i:02d}", str(i))
    flush(db)
    first = stats(db)["keys_indexed"]
    check(first > 0, "Expected keys_indexed > 0 after first flush")

    for i in range(12):
        put(db, f"b:{i:02d}", str(i))
    flush(db)
    second = stats(db)["keys_indexed"]
    expect_eq(second, first * 2, "keys_indexed sums across all SSTables")
