"""Stage 7 — Expiry: support SET key val PX ms (and EX s)."""
import time
from harness import expect_eq, server
from redis_helpers import DEFAULT_PORT, RedisClient


def test_set_with_expiry():
    with server(port=DEFAULT_PORT) as prog:
        with RedisClient(DEFAULT_PORT) as c:
            expect_eq(c.cmd("SET", "ephemeral", "val", "PX", "120", logs=prog.logs), "OK", "SET PX", prog.logs())
            expect_eq(c.cmd("GET", "ephemeral", logs=prog.logs), "val", "before expiry", prog.logs())
            time.sleep(0.2)
            expect_eq(c.cmd("GET", "ephemeral", logs=prog.logs), None, "after expiry", prog.logs())
            expect_eq(c.cmd("SET", "stay", "here", "EX", "5", logs=prog.logs), "OK", "SET EX", prog.logs())
            expect_eq(c.cmd("GET", "stay", logs=prog.logs), "here", "active EX key", prog.logs())
