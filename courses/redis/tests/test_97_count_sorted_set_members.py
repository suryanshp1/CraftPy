"""Stage 97 — ZCARD returns the cardinality of a sorted set."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_zcard():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("ZCARD", "missing", logs=prog.logs), 0, "missing zcard", prog.logs())
            c.cmd("ZADD", "z", "1", "a", "2", "b", "3", "c", logs=prog.logs)
            expect_eq(c.cmd("ZCARD", "z", logs=prog.logs), 3, "zcard 3", prog.logs())
