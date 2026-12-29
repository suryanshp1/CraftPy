"""Stage 24 — Configure listening port via --port flag."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_configure_listening_port():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("PING", logs=prog.logs), "PONG", "PING on custom port", prog.logs())
