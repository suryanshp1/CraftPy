"""Stage 108 — BITOP OR combines bitmaps with bitwise OR."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_bitop_or():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("SET", "k1", b"\x0f", logs=prog.logs)
            c.cmd("SET", "k2", b"\xf0\xaa", logs=prog.logs)
            expect_eq(c.cmd("BITOP", "OR", "dest", "k1", "k2", logs=prog.logs), 2, "OR len", prog.logs())
            expect_eq(c.cmd_bytes("GET", "dest", logs=prog.logs), b"\xff\xaa", "OR bytes", prog.logs())
