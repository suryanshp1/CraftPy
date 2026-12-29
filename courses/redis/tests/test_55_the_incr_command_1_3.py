"""Stage 55 — INCR increments an existing numeric key."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_incr_existing_key():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("SET", "foo", "5", logs=prog.logs)
            expect_eq(c.cmd("INCR", "foo", logs=prog.logs), 6, "INCR 5 -> 6", prog.logs())
            expect_eq(c.cmd("GET", "foo", logs=prog.logs), "6", "GET after INCR", prog.logs())
