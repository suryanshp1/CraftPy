"""Stage 91 — UNSUBSCRIBE removes a channel and decrements count."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_unsubscribe():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as sub, RedisClient(port) as pub:
            sub.cmd("SUBSCRIBE", "c1", logs=prog.logs)
            sub.cmd("SUBSCRIBE", "c2", logs=prog.logs)
            expect_eq(sub.cmd("UNSUBSCRIBE", "c1", logs=prog.logs), ["unsubscribe", "c1", 1], "unsub c1", prog.logs())
            expect_eq(pub.cmd("PUBLISH", "c1", "miss", logs=prog.logs), 0, "c1 has 0 subs", prog.logs())
            expect_eq(sub.cmd("UNSUBSCRIBE", "c2", logs=prog.logs), ["unsubscribe", "c2", 0], "unsub c2", prog.logs())
            # Back in normal mode: PING returns simple string "PONG"
            expect_eq(sub.cmd("PING", logs=prog.logs), "PONG", "normal mode restored", prog.logs())
