"""Stage 99 — ZREM removes members and returns the removed count."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_zrem():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("ZADD", "z", "1", "a", "2", "b", "3", "c", logs=prog.logs)
            expect_eq(c.cmd("ZREM", "z", "b", "missing", logs=prog.logs), 1, "ZREM count", prog.logs())
            expect_eq(c.cmd("ZRANGE", "z", "0", "-1", logs=prog.logs), ["a", "c"], "after ZREM", prog.logs())
