"""Stage 103 — GET reads a bitmap written with SETBIT back as a byte string."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_read_bits_as_string():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            # 'A' = 0x41 = 01000001 -> bits 1 and 7 set
            c.cmd("SETBIT", "s", "1", "1", logs=prog.logs)
            c.cmd("SETBIT", "s", "7", "1", logs=prog.logs)
            expect_eq(c.cmd_bytes("GET", "s", logs=prog.logs), b"A", "bitmap as string", prog.logs())
