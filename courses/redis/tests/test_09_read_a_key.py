"""Stage 9 — Read a single key from an RDB file via KEYS *."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port, write_rdb


def test_rdb_read_single_key(tmp_path):
    write_rdb(str(tmp_path), "dump.rdb", [("foo", "bar", None)])
    port = free_port()
    with server("--port", port, "--dir", str(tmp_path), "--dbfilename", "dump.rdb", port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("KEYS", "*", logs=prog.logs), ["foo"], "KEYS *", prog.logs())
