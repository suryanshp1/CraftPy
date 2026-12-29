"""Stage 75 — RPUSH appends an element to an existing list."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_append_single():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("RPUSH", "l", "a", logs=prog.logs), 1, "len 1", prog.logs())
            expect_eq(c.cmd("RPUSH", "l", "b", logs=prog.logs), 2, "len 2", prog.logs())
            expect_eq(c.cmd("RPUSH", "l", "c", logs=prog.logs), 3, "len 3", prog.logs())
