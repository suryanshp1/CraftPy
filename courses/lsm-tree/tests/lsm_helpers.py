"""Helpers shared by the LSM-Tree stage tests."""

from __future__ import annotations

import json
import struct
from pathlib import Path

from harness import check, fail, run_program

WAL_HDR = struct.Struct(">II")


def run_ok(db_dir: Path, *args: object):
    res = run_program(str(db_dir), *args)
    if res.returncode != 0:
        fail(
            f"Expected exit code 0 for {list(map(str, args))}, got {res.returncode}.",
            res.logs,
        )
    return res


def put(db_dir: Path, key: str, value: str) -> str:
    res = run_ok(db_dir, "put", key, value)
    return res.stdout.strip()


def get(db_dir: Path, key: str) -> str:
    res = run_ok(db_dir, "get", key)
    return res.stdout.rstrip("\r\n")


def delete(db_dir: Path, key: str) -> str:
    res = run_ok(db_dir, "delete", key)
    return res.stdout.strip()


def flush(db_dir: Path) -> str:
    res = run_ok(db_dir, "flush")
    return res.stdout.strip()


def compact(db_dir: Path) -> str:
    res = run_ok(db_dir, "compact")
    return res.stdout.strip()


def scan(db_dir: Path, start: str, end: str) -> list[str]:
    res = run_ok(db_dir, "scan", start, end)
    text = res.stdout.strip()
    if not text:
        return []
    return text.splitlines()


def stats(db_dir: Path) -> dict:
    res = run_ok(db_dir, "stats")
    text = res.stdout.strip()
    check(bool(text), "Expected JSON output from `stats`, got empty output.", res.logs)
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        fail(f"`stats` output is not valid JSON ({exc}): {text!r}", res.logs)
    check(isinstance(data, dict), f"Expected JSON object from `stats`, got {type(data).__name__}.", res.logs)
    return data


def wal_frame_offsets(wal_bytes: bytes) -> list[tuple[int, int]]:
    """Return list of (frame_start_offset, payload_length) from a binary WAL."""
    out: list[tuple[int, int]] = []
    pos = 0
    total = len(wal_bytes)
    while pos + WAL_HDR.size <= total:
        length, _crc = WAL_HDR.unpack_from(wal_bytes, pos)
        if length == 0 or pos + WAL_HDR.size + length > total:
            break
        out.append((pos, length))
        pos += WAL_HDR.size + length
    return out
