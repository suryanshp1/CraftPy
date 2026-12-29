"""Stage 81 — LPOP removes and returns the first element."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_lpop_single():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("LPOP", "missing", logs=prog.logs), None, "LPOP missing", prog.logs())
            c.cmd("RPUSH", "l", "a", "b", logs=prog.logs)
            expect_eq(c.cmd("LPOP", "l", logs=prog.logs), "a", "first pop", prog.logs())
            expect_eq(c.cmd("LPOP", "l", logs=prog.logs), "b", "second pop", prog.logs())
            expect_eq(c.cmd("LPOP", "l", logs=prog.logs), None, "empty pop", prog.logs())
