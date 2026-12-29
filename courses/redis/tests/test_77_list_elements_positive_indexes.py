"""Stage 77 — LRANGE with positive start/stop indexes (inclusive)."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_lrange_positive():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("RPUSH", "l", "a", "b", "c", "d", logs=prog.logs)
            expect_eq(c.cmd("LRANGE", "l", "0", "1", logs=prog.logs), ["a", "b"], "0..1", prog.logs())
            expect_eq(c.cmd("LRANGE", "l", "1", "99", logs=prog.logs), ["b", "c", "d"], "clamped stop", prog.logs())
            expect_eq(c.cmd("LRANGE", "l", "3", "1", logs=prog.logs), [], "start > stop", prog.logs())
            expect_eq(c.cmd("LRANGE", "missing", "0", "1", logs=prog.logs), [], "missing list", prog.logs())
