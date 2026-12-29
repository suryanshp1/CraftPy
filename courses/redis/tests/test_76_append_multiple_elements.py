"""Stage 76 — RPUSH appends multiple elements in order."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_append_multiple():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("RPUSH", "l", "a", "b", "c", logs=prog.logs), 3, "multi RPUSH", prog.logs())
            expect_eq(c.cmd("LRANGE", "l", "0", "-1", logs=prog.logs), ["a", "b", "c"], "order preserved", prog.logs())
