"""Stage 6 — Read data from multiple columns."""
from collections import Counter
from pathlib import Path

from harness import expect_eq
from sqlite_helpers import assert_no_sqlite3_import, create_db, create_sample_db, output_lines, run_sqlite


def test_multiple_columns_in_order_and_reversed(tmp_path: Path):
    assert_no_sqlite3_import()
    db = create_sample_db(tmp_path / "sample.db")

    res = run_sqlite(db, "SELECT name, color FROM apples")
    expect_eq(
        Counter(output_lines(res)),
        Counter([
            "Granny Smith|Light Green",
            "Fuji|Red",
            "Honeycrisp|Blush Red",
            "Golden Delicious|Yellow",
            "Gala|Red",
            "Opal|Yellow",
        ]),
        "name|color rows",
        res.logs,
    )

    res2 = run_sqlite(db, "SELECT color, name FROM apples")
    expect_eq(
        Counter(output_lines(res2)),
        Counter([
            "Light Green|Granny Smith",
            "Red|Fuji",
            "Blush Red|Honeycrisp",
            "Yellow|Golden Delicious",
            "Red|Gala",
            "Yellow|Opal",
        ]),
        "color|name rows",
        res2.logs,
    )


def test_three_columns_with_rowid_alias_and_null(tmp_path: Path):
    assert_no_sqlite3_import()
    db = create_sample_db(tmp_path / "sample.db")
    res = run_sqlite(db, "SELECT id, name, notes FROM apples")
    expect_eq(
        Counter(output_lines(res)),
        Counter([
            "1|Granny Smith|Tart",
            "2|Fuji|Sweet",
            "3|Honeycrisp|",
            "4|Golden Delicious|Crisp",
            "5|Gala|Mild",
            "6|Opal|Zero note",
        ]),
        "id|name|notes rows",
        res.logs,
    )


def test_quoted_identifiers(tmp_path: Path):
    assert_no_sqlite3_import()
    db = create_db(
        tmp_path / "quoted.db",
        ['CREATE TABLE "fresh fruits" ("fruit name" TEXT, "avg weight" INTEGER)'],
        [
            ('INSERT INTO "fresh fruits" VALUES (?, ?)', ("Mango", 320)),
            ('INSERT INTO "fresh fruits" VALUES (?, ?)', ("Kiwi", 75)),
        ],
    )
    res = run_sqlite(db, 'SELECT "fruit name", "avg weight" FROM "fresh fruits"')
    expect_eq(Counter(output_lines(res)), Counter(["Mango|320", "Kiwi|75"]), "quoted table rows", res.logs)
