"""Stage 95 — ZRANGE lists sorted set members in ascending order."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_zrange_positive():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("ZADD", "z", "3", "c", "1", "a", "2", "b", "2", "aa", logs=prog.logs)
            expect_eq(c.cmd("ZRANGE", "z", "0", "2", logs=prog.logs), ["a", "aa", "b"], "ZRANGE 0 2", prog.logs())
            expect_eq(c.cmd("ZRANGE", "missing", "0", "1", logs=prog.logs), [], "missing zset", prog.logs())
