"""Stage 12 — Read multiple string values from an RDB file."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port, write_rdb


def test_rdb_read_multiple_values(tmp_path):
    entries = [("apple", "red", None), ("banana", "yellow", None), ("grape", "purple", None)]
    write_rdb(str(tmp_path), "dump.rdb", entries)
    port = free_port()
    with server("--port", port, "--dir", str(tmp_path), "--dbfilename", "dump.rdb", port=port) as prog:
        with RedisClient(port) as c:
            for k, v, _ in entries:
                expect_eq(c.cmd("GET", k, logs=prog.logs), v, f"GET {k}", prog.logs())
