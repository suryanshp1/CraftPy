"""Stage 88 — PING in subscribed mode returns ["pong", ""]."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_ping_in_subscribed_mode():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("SUBSCRIBE", "chan", logs=prog.logs)
            expect_eq(c.cmd("PING", logs=prog.logs), ["pong", ""], "PING in subscribed mode", prog.logs())
            expect_eq(c.cmd("PING", "hello", logs=prog.logs), ["pong", "hello"], "PING msg in subscribed mode", prog.logs())
