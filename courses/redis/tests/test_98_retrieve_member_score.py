"""Stage 98 — ZSCORE returns the score of a member as a bulk string."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_zscore():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("ZADD", "z", "3.5", "pi", logs=prog.logs)
            expect_eq(c.cmd("ZSCORE", "z", "pi", logs=prog.logs), "3.5", "ZSCORE float", prog.logs())
            expect_eq(c.cmd("ZSCORE", "z", "nope", logs=prog.logs), None, "ZSCORE missing", prog.logs())
