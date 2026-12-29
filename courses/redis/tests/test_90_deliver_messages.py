"""Stage 90 — PUBLISH delivers ["message", channel, payload] to all subscribers."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_deliver_messages():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as s1, RedisClient(port) as s2, RedisClient(port) as pub:
            s1.cmd("SUBSCRIBE", "alerts", logs=prog.logs)
            s2.cmd("SUBSCRIBE", "alerts", logs=prog.logs)
            expect_eq(pub.cmd("PUBLISH", "alerts", "boom", logs=prog.logs), 2, "delivered count", prog.logs())
            expect_eq(s1.read_resp(logs=prog.logs), ["message", "alerts", "boom"], "s1 msg", prog.logs())
            expect_eq(s2.read_resp(logs=prog.logs), ["message", "alerts", "boom"], "s2 msg", prog.logs())
