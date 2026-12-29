"""Stage 68 — EXEC aborts returning null array when a watched key was modified."""
from harness import expect_eq, server
from redis_helpers import NULL_ARRAY, RedisClient, free_port


def test_watch_detects_modification():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c1, RedisClient(port) as c2:
            c1.cmd("SET", "bal", "10", logs=prog.logs)
            c1.cmd("WATCH", "bal", logs=prog.logs)
            c2.cmd("SET", "bal", "99", logs=prog.logs)
            c1.cmd("MULTI", logs=prog.logs)
            c1.cmd("SET", "bal", "20", logs=prog.logs)
            expect_eq(c1.cmd("EXEC", logs=prog.logs), NULL_ARRAY, "aborted EXEC", prog.logs())
            expect_eq(c2.cmd("GET", "bal", logs=prog.logs), "99", "value untouched", prog.logs())
