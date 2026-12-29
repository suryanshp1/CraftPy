"""Stage 102 — GETBIT reads bits from a regular string in big-endian bit order."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_read_string_as_bits():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            # 'A' = 0x41 = 0b01000001
            c.cmd("SET", "s", "A", logs=prog.logs)
            bits = [c.cmd("GETBIT", "s", str(i), logs=prog.logs) for i in range(8)]
            expect_eq(bits, [0, 1, 0, 0, 0, 0, 0, 1], "bits of 'A'", prog.logs())
