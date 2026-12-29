"""Stage 6 — Implement SET and GET commands with null bulk string for missing keys."""
from harness import expect_eq, server
from redis_helpers import DEFAULT_PORT, RedisClient


def test_set_and_get():
    with server(port=DEFAULT_PORT) as prog:
        with RedisClient(DEFAULT_PORT) as c:
            expect_eq(c.cmd("GET", "missing", logs=prog.logs), None, "missing key", prog.logs())
            expect_eq(c.cmd("SET", "foo", "bar", logs=prog.logs), "OK", "SET reply", prog.logs())
            expect_eq(c.cmd("GET", "foo", logs=prog.logs), "bar", "GET foo", prog.logs())
            expect_eq(c.cmd("SET", "foo", "baz", logs=prog.logs), "OK", "overwrite SET", prog.logs())
            expect_eq(c.cmd("GET", "foo", logs=prog.logs), "baz", "GET overwritten foo", prog.logs())
