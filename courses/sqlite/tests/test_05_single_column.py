"""Stage 5 — Read data from a single column."""
from collections import Counter
from pathlib import Path

from harness import expect_eq
from sqlite_helpers import assert_no_sqlite3_import, create_db, create_sample_db, output_lines, run_sqlite


def test_read_text_columns(tmp_path: Path):
    assert_no_sqlite3_import()
    db = create_sample_db(tmp_path / "sample.db")

    res = run_sqlite(db, "SELECT name FROM apples")
    expect_eq(
        Counter(output_lines(res)),
        Counter(["Granny Smith", "Fuji", "Honeycrisp", "Golden Delicious", "Gala", "Opal"]),
        "apple names",
        res.logs,
    )

    res2 = run_sqlite(db, "SELECT color FROM apples")
    expect_eq(
        Counter(output_lines(res2)),
        Counter(["Light Green", "Red", "Blush Red", "Yellow", "Red", "Yellow"]),
        "apple colors",
        res2.logs,
    )


def test_read_rowid_alias_and_integers_and_null(tmp_path: Path):
    assert_no_sqlite3_import()
    db = create_sample_db(tmp_path / "sample.db")

    res_ids = run_sqlite(db, "SELECT id FROM bananas")
    expect_eq(Counter(output_lines(res_ids)), Counter(["10", "25"]), "banana rowid-alias ids", res_ids.logs)

    res_notes = run_sqlite(db, "SELECT notes FROM apples")
    expect_eq(
        Counter(output_lines(res_notes)),
        Counter(["Tart", "Sweet", "", "Crisp", "Mild", "Zero note"]),
        "apple notes (including NULL as empty string)",
        res_notes.logs,
    )

    res_weights = run_sqlite(db, "SELECT weight FROM apples")
    expect_eq(
        Counter(output_lines(res_weights)),
        Counter(["180", "210", "240", "190", "170", "0"]),
        "apple weights (including serial type 8 for 0)",
        res_weights.logs,
    )


def test_integer_serial_types(tmp_path: Path):
    assert_no_sqlite3_import()
    values = [0, 1, -1, 42, 300, -1000, 100000, 5_000_000_000, -9_000_000_000]
    db = create_db(
        tmp_path / "ints.db",
        ["CREATE TABLE nums (v INTEGER)"],
        [("INSERT INTO nums (v) VALUES (?)", (v,)) for v in values],
    )
    res = run_sqlite(db, "SELECT v FROM nums")
    expect_eq(Counter(output_lines(res)), Counter(str(v) for v in values), "integer values", res.logs)
