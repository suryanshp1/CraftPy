"""Stage 1 — Memtable put/get persistence via WAL."""

from pathlib import Path

from harness import check, expect_eq
from lsm_helpers import get, put


def test_put_creates_dir_and_persists(tmp_path: Path):
    db = tmp_path / "nested" / "db"
    expect_eq(put(db, "user:1", "alice"), "OK", "put response")
    check(db.exists(), "Expected <db_dir> to be created automatically.")
    check((db / "wal.log").exists(), "Expected wal.log to be created after put.")
    expect_eq(get(db, "user:1"), "alice", "persisted value for user:1")


def test_missing_key_returns_not_found(tmp_path: Path):
    db = tmp_path / "db"
    expect_eq(get(db, "absent"), "NOT_FOUND", "missing key response")


def test_overwrite_returns_latest_value(tmp_path: Path):
    db = tmp_path / "db"
    expect_eq(put(db, "k", "first"), "OK", "first put")
    expect_eq(put(db, "k", "second"), "OK", "overwrite put")
    expect_eq(put(db, "k", "third"), "OK", "second overwrite put")
    expect_eq(get(db, "k"), "third", "overwritten value")


def test_unicode_and_empty_values(tmp_path: Path):
    db = tmp_path / "db"
    put(db, "greeting", "café ☕")
    put(db, "empty", "")
    expect_eq(get(db, "greeting"), "café ☕", "UTF-8 value")
    expect_eq(get(db, "empty"), "", "empty string value")
