"""Stage 85 — SUBSCRIBE to a single channel."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_subscribe_single():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(
                c.cmd("SUBSCRIBE", "news", logs=prog.logs),
                ["subscribe", "news", 1],
                "SUBSCRIBE reply",
                prog.logs(),
            )
