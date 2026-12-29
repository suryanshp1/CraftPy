"""Stage 92 — ZADD creates a sorted set and returns 1."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_create_sorted_set():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("ZADD", "scores", "1.5", "alice", logs=prog.logs), 1, "ZADD new", prog.logs())
            expect_eq(c.cmd("TYPE", "scores", logs=prog.logs), "zset", "TYPE zset", prog.logs())
