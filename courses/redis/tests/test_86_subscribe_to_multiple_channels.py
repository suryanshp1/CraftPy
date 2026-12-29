"""Stage 86 — SUBSCRIBE to multiple channels updates the subscription count."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_subscribe_multiple():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("SUBSCRIBE", "c1", logs=prog.logs), ["subscribe", "c1", 1], "sub c1", prog.logs())
            expect_eq(c.cmd("SUBSCRIBE", "c2", logs=prog.logs), ["subscribe", "c2", 2], "sub c2", prog.logs())
