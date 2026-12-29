"""Stage 104 — SETBIT grows the bitmap with zero bytes when writing high offsets."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_grow_bitmap():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("SETBIT", "g", "15", "1", logs=prog.logs)
            expect_eq(c.cmd_bytes("GET", "g", logs=prog.logs), b"\x00\x01", "grown bitmap bytes", prog.logs())
            expect_eq(c.cmd("GETBIT", "g", "8", logs=prog.logs), 0, "zero padded bit", prog.logs())
            expect_eq(c.cmd("GETBIT", "g", "15", logs=prog.logs), 1, "high bit set", prog.logs())
