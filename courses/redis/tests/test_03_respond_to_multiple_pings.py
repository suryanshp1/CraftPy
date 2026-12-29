"""Stage 3 — Respond to multiple PINGs on the same TCP connection."""
from harness import expect_eq, server
from redis_helpers import DEFAULT_PORT, RedisClient


def test_multiple_pings_same_connection():
    with server(port=DEFAULT_PORT) as prog:
        with RedisClient(DEFAULT_PORT) as c:
            for i in range(5):
                expect_eq(c.cmd("PING", logs=prog.logs), "PONG", f"PING #{i+1}", prog.logs())
