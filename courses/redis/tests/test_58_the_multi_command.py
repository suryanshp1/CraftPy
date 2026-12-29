"""Stage 58 — MULTI starts a transaction and returns +OK."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_multi_command():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("MULTI", logs=prog.logs), "OK", "MULTI", prog.logs())
