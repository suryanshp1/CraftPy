"""Stage 96 — ZRANGE supports negative indexes."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_zrange_negative():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("ZADD", "z", "1", "a", "2", "b", "3", "c", "4", "d", logs=prog.logs)
            expect_eq(c.cmd("ZRANGE", "z", "-2", "-1", logs=prog.logs), ["c", "d"], "ZRANGE -2 -1", prog.logs())
            expect_eq(c.cmd("ZRANGE", "z", "0", "-1", logs=prog.logs), ["a", "b", "c", "d"], "ZRANGE 0 -1", prog.logs())
