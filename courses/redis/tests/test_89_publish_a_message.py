"""Stage 89 — PUBLISH returns the number of subscribed clients on a channel."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_publish_count():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as s1, RedisClient(port) as s2, RedisClient(port) as pub:
            expect_eq(pub.cmd("PUBLISH", "room", "hi", logs=prog.logs), 0, "0 subscribers", prog.logs())
            s1.cmd("SUBSCRIBE", "room", logs=prog.logs)
            expect_eq(pub.cmd("PUBLISH", "room", "hi", logs=prog.logs), 1, "1 subscriber", prog.logs())
            s2.cmd("SUBSCRIBE", "room", logs=prog.logs)
            expect_eq(pub.cmd("PUBLISH", "room", "hi", logs=prog.logs), 2, "2 subscribers", prog.logs())
