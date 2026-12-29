"""Stage 82 — LPOP with count removes and returns multiple elements as an array."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_lpop_multiple():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("RPUSH", "l", "a", "b", "c", "d", logs=prog.logs)
            expect_eq(c.cmd("LPOP", "l", "2", logs=prog.logs), ["a", "b"], "LPOP 2", prog.logs())
            expect_eq(c.cmd("LPOP", "l", "10", logs=prog.logs), ["c", "d"], "LPOP remaining", prog.logs())
            expect_eq(c.cmd("LPOP", "l", "2", logs=prog.logs), None, "LPOP empty", prog.logs())
