"""Stage 10 — Read a string value from an RDB file via GET."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port, write_rdb


def test_rdb_read_string_value(tmp_path):
    write_rdb(str(tmp_path), "dump.rdb", [("strawberry", "blueberry", None)])
    port = free_port()
    with server("--port", port, "--dir", str(tmp_path), "--dbfilename", "dump.rdb", port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("GET", "strawberry", logs=prog.logs), "blueberry", "GET from RDB", prog.logs())
            expect_eq(c.cmd("GET", "missing", logs=prog.logs), None, "GET missing", prog.logs())
