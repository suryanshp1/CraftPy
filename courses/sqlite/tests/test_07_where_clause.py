"""Stage 7 — Filter data with a WHERE clause."""
from collections import Counter
from pathlib import Path

from harness import expect_eq
from sqlite_helpers import assert_no_sqlite3_import, create_sample_db, output_lines, run_sqlite


def test_where_string_equality(tmp_path: Path):
    assert_no_sqlite3_import()
    db = create_sample_db(tmp_path / "sample.db")

    res = run_sqlite(db, "SELECT name, color FROM apples WHERE color = 'Yellow'")
    expect_eq(
        Counter(output_lines(res)),
        Counter(["Golden Delicious|Yellow", "Opal|Yellow"]),
        "yellow apples",
        res.logs,
    )

    res2 = run_sqlite(db, "SELECT id, name FROM apples WHERE color = 'Red'")
    expect_eq(
        Counter(output_lines(res2)),
        Counter(["2|Fuji", "5|Gala"]),
        "red apples with rowid alias",
        res2.logs,
    )


def test_where_no_matches_and_unselected_column(tmp_path: Path):
    assert_no_sqlite3_import()
    db = create_sample_db(tmp_path / "sample.db")

    res = run_sqlite(db, "SELECT name FROM apples WHERE color = 'Purple'")
    expect_eq(output_lines(res), [], "purple apples (none)", res.logs)

    res2 = run_sqlite(db, "SELECT name FROM apples WHERE weight = 180")
    expect_eq(output_lines(res2), ["Granny Smith"], "apple weighing 180", res2.logs)
