"""Stage 1 — Print page size: read the 2-byte big-endian page size from the DB header."""
from pathlib import Path

from harness import check
from sqlite_helpers import assert_no_sqlite3_import, create_db, run_sqlite


def _check_page_size(tmp_path: Path, page_size: int) -> None:
    assert_no_sqlite3_import()
    db = create_db(
        tmp_path / f"size_{page_size}.db",
        ["CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)"],
        page_size=page_size,
    )
    res = run_sqlite(db, ".dbinfo")
    expected = f"database page size: {page_size}"
    check(
        expected in res.stdout,
        f"Expected stdout to contain {expected!r}.\nGot stdout: {res.stdout!r}",
        res.logs,
    )


def test_default_page_size_4096(tmp_path: Path):
    _check_page_size(tmp_path, 4096)


def test_page_size_1024(tmp_path: Path):
    _check_page_size(tmp_path, 1024)


def test_page_size_8192(tmp_path: Path):
    _check_page_size(tmp_path, 8192)


def test_page_size_65536(tmp_path: Path):
    # SQLite encodes a 65536-byte page size as the value 1 at offset 16.
    _check_page_size(tmp_path, 65536)
