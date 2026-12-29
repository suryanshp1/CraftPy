"""Stage 107 — BITOP AND zero-pads shorter bitmaps to the longest input length."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_bitop_and_different_lengths():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("SET", "short", b"\xff", logs=prog.logs)
            c.cmd("SET", "long", b"\x0f\xaa\x55", logs=prog.logs)
            expect_eq(c.cmd("BITOP", "AND", "dest", "short", "long", logs=prog.logs), 3, "max length", prog.logs())
            expect_eq(c.cmd_bytes("GET", "dest", logs=prog.logs), b"\x0f\x00\x00", "zero-padded AND", prog.logs())
