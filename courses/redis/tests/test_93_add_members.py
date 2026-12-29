"""Stage 93 — ZADD adds new members and updates existing member scores without double-counting."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_zadd_update_members():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("ZADD", "z", "10", "a", logs=prog.logs), 1, "add a", prog.logs())
            expect_eq(c.cmd("ZADD", "z", "20", "b", logs=prog.logs), 1, "add b", prog.logs())
            expect_eq(c.cmd("ZADD", "z", "5", "a", logs=prog.logs), 0, "update a returns 0", prog.logs())
