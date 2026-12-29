"""Stage 13 — Read RDB values with millisecond expiry timestamps."""
import time
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port, write_rdb


def test_rdb_read_with_expiry(tmp_path):
    now_ms = int(time.time() * 1000)
    entries = [
        ("expired_key", "gone", now_ms - 5000),
        ("live_key", "present", now_ms + 60000),
    ]
    write_rdb(str(tmp_path), "dump.rdb", entries)
    port = free_port()
    with server("--port", port, "--dir", str(tmp_path), "--dbfilename", "dump.rdb", port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("GET", "expired_key", logs=prog.logs), None, "expired RDB key", prog.logs())
            expect_eq(c.cmd("GET", "live_key", logs=prog.logs), "present", "live RDB key", prog.logs())
            expect_eq(c.cmd("KEYS", "*", logs=prog.logs), ["live_key"], "KEYS * excludes expired", prog.logs())
