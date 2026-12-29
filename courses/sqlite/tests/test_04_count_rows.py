"""Stage 4 — Count rows in a table: SELECT COUNT(*) FROM <table>."""
from pathlib import Path

from harness import expect_eq
from sqlite_helpers import assert_no_sqlite3_import, create_db, create_sample_db, output_lines, run_sqlite


def test_count_rows_in_sample_tables(tmp_path: Path):
    assert_no_sqlite3_import()
    db = create_sample_db(tmp_path / "sample.db")
    res = run_sqlite(db, "SELECT COUNT(*) FROM apples")
    expect_eq(output_lines(res), ["6"], "COUNT(*) for apples", res.logs)

    res2 = run_sqlite(db, "select count(*) from oranges")
    expect_eq(output_lines(res2), ["6"], "case-insensitive COUNT(*) for oranges", res2.logs)


def test_count_rows_empty_table(tmp_path: Path):
    assert_no_sqlite3_import()
    db = create_db(tmp_path / "empty.db", ["CREATE TABLE empty_tbl (id INTEGER PRIMARY KEY, x TEXT)"])
    res = run_sqlite(db, "SELECT COUNT(*) FROM empty_tbl")
    expect_eq(output_lines(res), ["0"], "COUNT(*) for empty table", res.logs)
