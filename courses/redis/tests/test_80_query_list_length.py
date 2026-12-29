"""Stage 80 — LLEN returns the length of a list (0 if missing)."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_llen():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("LLEN", "missing", logs=prog.logs), 0, "missing len", prog.logs())
            c.cmd("RPUSH", "l", "x", "y", "z", logs=prog.logs)
            expect_eq(c.cmd("LLEN", "l", logs=prog.logs), 3, "len 3", prog.logs())
