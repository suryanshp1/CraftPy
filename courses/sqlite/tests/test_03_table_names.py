"""Stage 3 — Print table names: parse sqlite_schema records for .tables."""
from pathlib import Path

from harness import check, expect_eq
from sqlite_helpers import assert_no_sqlite3_import, create_db, create_sample_db, run_sqlite


def test_lists_tables_excluding_sqlite_sequence(tmp_path: Path):
    assert_no_sqlite3_import()
    db = create_sample_db(tmp_path / "sample.db")
    res = run_sqlite(db, ".tables")
    got = res.stdout.strip().split()
    check(
        "sqlite_sequence" not in got,
        f".tables should omit internal table 'sqlite_sequence', got {res.stdout!r}",
        res.logs,
    )
    expect_eq(set(got), {"apples", "oranges", "bananas"}, "table names", res.logs)


def test_lists_multiple_custom_tables(tmp_path: Path):
    assert_no_sqlite3_import()
    expected = {"users", "orders", "products", "reviews", "sessions"}
    db = create_db(
        tmp_path / "shop.db",
        [f"CREATE TABLE {name} (id INTEGER PRIMARY KEY, val TEXT)" for name in sorted(expected)],
    )
    res = run_sqlite(db, ".tables")
    got = res.stdout.strip().split()
    expect_eq(set(got), expected, "table names", res.logs)
