"""Stage 70 — Watching a missing key aborts EXEC if another client creates it."""
from harness import expect_eq, server
from redis_helpers import NULL_ARRAY, RedisClient, free_port


def test_watch_missing_key():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c1, RedisClient(port) as c2:
            c1.cmd("WATCH", "ghost", logs=prog.logs)
            c2.cmd("SET", "ghost", "boo", logs=prog.logs)
            c1.cmd("MULTI", logs=prog.logs)
            c1.cmd("SET", "ghost", "mine", logs=prog.logs)
            expect_eq(c1.cmd("EXEC", logs=prog.logs), NULL_ARRAY, "aborted when missing key created", prog.logs())
            expect_eq(c2.cmd("GET", "ghost", logs=prog.logs), "boo", "other value kept", prog.logs())
