"""Stage 2 — Tombstone deletes and resurrection."""

from pathlib import Path

from harness import expect_eq
from lsm_helpers import delete, get, put


def test_delete_hides_existing_key(tmp_path: Path):
    db = tmp_path / "db"
    put(db, "session:1", "active")
    expect_eq(delete(db, "session:1"), "OK", "delete response")
    expect_eq(get(db, "session:1"), "NOT_FOUND", "deleted key should return NOT_FOUND")


def test_delete_missing_key_is_safe(tmp_path: Path):
    db = tmp_path / "db"
    expect_eq(delete(db, "never-existed"), "OK", "deleting missing key should return OK")
    expect_eq(get(db, "never-existed"), "NOT_FOUND", "missing key remains NOT_FOUND")


def test_reput_resurrects_deleted_key(tmp_path: Path):
    db = tmp_path / "db"
    put(db, "k", "v1")
    delete(db, "k")
    expect_eq(get(db, "k"), "NOT_FOUND", "after delete")
    put(db, "k", "v2")
    expect_eq(get(db, "k"), "v2", "after re-put")


def test_empty_value_distinct_from_tombstone(tmp_path: Path):
    db = tmp_path / "db"
    put(db, "blank", "")
    expect_eq(get(db, "blank"), "", "empty string value should not be treated as deleted")
    delete(db, "blank")
    expect_eq(get(db, "blank"), "NOT_FOUND", "deleted empty-string key should return NOT_FOUND")
