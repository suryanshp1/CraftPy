"""Stage 73 — DISCARD automatically unwatches all watched keys."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_unwatch_on_discard():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c1, RedisClient(port) as c2:
            c1.cmd("SET", "k", "1", logs=prog.logs)
            c1.cmd("WATCH", "k", logs=prog.logs)
            c1.cmd("MULTI", logs=prog.logs)
            c1.cmd("SET", "k", "2", logs=prog.logs)
            expect_eq(c1.cmd("DISCARD", logs=prog.logs), "OK", "DISCARD", prog.logs())
            c2.cmd("SET", "k", "3", logs=prog.logs)
            c1.cmd("MULTI", logs=prog.logs)
            c1.cmd("SET", "k", "4", logs=prog.logs)
            expect_eq(c1.cmd("EXEC", logs=prog.logs), ["OK"], "EXEC succeeds after DISCARD cleared WATCH", prog.logs())
