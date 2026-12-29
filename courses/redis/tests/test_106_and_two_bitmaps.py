"""Stage 106 — BITOP AND combines two equal-length bitmaps."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_bitop_and():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("SET", "k1", b"\x0f\xf0", logs=prog.logs)
            c.cmd("SET", "k2", b"\x33\xcc", logs=prog.logs)
            expect_eq(c.cmd("BITOP", "AND", "dest", "k1", "k2", logs=prog.logs), 2, "result length", prog.logs())
            expect_eq(c.cmd_bytes("GET", "dest", logs=prog.logs), b"\x03\xc0", "AND result bytes", prog.logs())
