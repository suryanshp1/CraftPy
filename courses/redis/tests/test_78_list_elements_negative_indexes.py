"""Stage 78 — LRANGE with negative indexes."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_lrange_negative():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("RPUSH", "l", "a", "b", "c", "d", logs=prog.logs)
            expect_eq(c.cmd("LRANGE", "l", "-2", "-1", logs=prog.logs), ["c", "d"], "-2..-1", prog.logs())
            expect_eq(c.cmd("LRANGE", "l", "-100", "1", logs=prog.logs), ["a", "b"], "clamped neg start", prog.logs())
