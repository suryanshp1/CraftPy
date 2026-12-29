"""Stage 105 — BITCOUNT counts set bits in a bitmap or string."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_bitcount():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("BITCOUNT", "missing", logs=prog.logs), 0, "missing BITCOUNT", prog.logs())
            c.cmd("SET", "s", "foobar", logs=prog.logs)
            expect_eq(c.cmd("BITCOUNT", "s", logs=prog.logs), 26, "BITCOUNT foobar", prog.logs())
            expect_eq(c.cmd("BITCOUNT", "s", "0", "0", logs=prog.logs), 4, "BITCOUNT byte 0 ('f')", prog.logs())
