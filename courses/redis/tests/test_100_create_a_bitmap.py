"""Stage 100 — SETBIT creates a bitmap and returns previous bit (0)."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_create_bitmap():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("SETBIT", "bm", "0", "1", logs=prog.logs), 0, "initial old bit", prog.logs())
            expect_eq(c.cmd("SETBIT", "bm", "0", "0", logs=prog.logs), 1, "replace 1 with 0", prog.logs())
