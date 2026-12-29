"""Stage 56 — INCR initializes a missing key to 1."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_incr_missing_key():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("INCR", "newcounter", logs=prog.logs), 1, "INCR missing -> 1", prog.logs())
            expect_eq(c.cmd("INCR", "newcounter", logs=prog.logs), 2, "INCR 1 -> 2", prog.logs())
