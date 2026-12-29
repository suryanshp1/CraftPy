"""Stage 64 — Runtime errors inside a transaction do not abort other commands."""
from harness import check, expect_eq, server
from redis_helpers import RedisClient, RespError, free_port


def test_failures_within_transactions():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("SET", "foo", "abc", logs=prog.logs)
            c.cmd("MULTI", logs=prog.logs)
            c.cmd("INCR", "foo", logs=prog.logs)
            c.cmd("SET", "bar", "ok", logs=prog.logs)
            replies = c.cmd("EXEC", logs=prog.logs)
            check(isinstance(replies[0], RespError), f"Expected error at slot 0, got {replies!r}", prog.logs())
            expect_eq(replies[1], "OK", "second command still runs", prog.logs())
            expect_eq(c.cmd("GET", "bar", logs=prog.logs), "ok", "bar persisted", prog.logs())
