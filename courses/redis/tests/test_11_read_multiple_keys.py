"""Stage 11 — Read multiple keys from an RDB file."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port, write_rdb


def test_rdb_read_multiple_keys(tmp_path):
    entries = [("alpha", "1", None), ("beta", "2", None), ("gamma", "3", None)]
    write_rdb(str(tmp_path), "dump.rdb", entries)
    port = free_port()
    with server("--port", port, "--dir", str(tmp_path), "--dbfilename", "dump.rdb", port=port) as prog:
        with RedisClient(port) as c:
            keys = sorted(c.cmd("KEYS", "*", logs=prog.logs))
            expect_eq(keys, ["alpha", "beta", "gamma"], "KEYS *", prog.logs())
