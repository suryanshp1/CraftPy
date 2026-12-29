"""Stage 62 — EXEC runs queued commands atomically and returns array of replies."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_execute_transaction():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("MULTI", logs=prog.logs)
            c.cmd("SET", "foo", "41", logs=prog.logs)
            c.cmd("INCR", "foo", logs=prog.logs)
            c.cmd("GET", "foo", logs=prog.logs)
            expect_eq(c.cmd("EXEC", logs=prog.logs), ["OK", 42, "42"], "EXEC replies", prog.logs())
