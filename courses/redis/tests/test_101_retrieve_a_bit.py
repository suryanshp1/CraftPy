"""Stage 101 — GETBIT retrieves bits and returns 0 out of range or for missing keys."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_getbit():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("GETBIT", "missing", "5", logs=prog.logs), 0, "missing GETBIT", prog.logs())
            c.cmd("SETBIT", "bm", "3", "1", logs=prog.logs)
            expect_eq(c.cmd("GETBIT", "bm", "3", logs=prog.logs), 1, "bit 3 set", prog.logs())
            expect_eq(c.cmd("GETBIT", "bm", "2", logs=prog.logs), 0, "bit 2 unset", prog.logs())
            expect_eq(c.cmd("GETBIT", "bm", "100", logs=prog.logs), 0, "out of range", prog.logs())
