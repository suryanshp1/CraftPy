"""Stage 2 — Print number of tables: count table entries in sqlite_schema on page 1."""
from pathlib import Path

from harness import check
from sqlite_helpers import assert_no_sqlite3_import, create_db, create_sample_db, run_sqlite


def test_single_table(tmp_path: Path):
    assert_no_sqlite3_import()
    db = create_db(
        tmp_path / "one.db",
        ["CREATE TABLE notes (id INTEGER PRIMARY KEY, body TEXT)"],
    )
    res = run_sqlite(db, ".dbinfo")
    check("database page size: 4096" in res.stdout, f"Missing page size in {res.stdout!r}", res.logs)
    check("number of tables: 1" in res.stdout, f"Expected 'number of tables: 1', got {res.stdout!r}", res.logs)


def test_multiple_tables(tmp_path: Path):
    assert_no_sqlite3_import()
    db = create_db(
        tmp_path / "three.db",
        [
            "CREATE TABLE apples (id INTEGER PRIMARY KEY, name TEXT)",
            "CREATE TABLE oranges (id INTEGER PRIMARY KEY, name TEXT)",
            "CREATE TABLE bananas (id INTEGER PRIMARY KEY, name TEXT)",
        ],
    )
    res = run_sqlite(db, ".dbinfo")
    check("database page size: 4096" in res.stdout, f"Missing page size in {res.stdout!r}", res.logs)
    check("number of tables: 3" in res.stdout, f"Expected 'number of tables: 3', got {res.stdout!r}", res.logs)


def test_tables_with_autoincrement_sequence(tmp_path: Path):
    assert_no_sqlite3_import()
    # apples & oranges use AUTOINCREMENT, so sqlite_schema contains an extra
    # internal table row named sqlite_sequence (4 table rows total).
    db = create_sample_db(tmp_path / "sample.db")
    res = run_sqlite(db, ".dbinfo")
    check("database page size: 4096" in res.stdout, f"Missing page size in {res.stdout!r}", res.logs)
    check("number of tables: 4" in res.stdout, f"Expected 'number of tables: 4', got {res.stdout!r}", res.logs)
