"""Stage 79 — LPUSH prepends elements in Redis order."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_lpush_elements():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("LPUSH", "l", "a", "b", "c", logs=prog.logs), 3, "LPUSH len", prog.logs())
            expect_eq(c.cmd("LRANGE", "l", "0", "-1", logs=prog.logs), ["c", "b", "a"], "LPUSH reversed order", prog.logs())
