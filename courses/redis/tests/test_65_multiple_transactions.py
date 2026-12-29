"""Stage 65 — Multiple transactions on one and multiple connections stay isolated."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_multiple_transactions():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c1, RedisClient(port) as c2:
            c1.cmd("MULTI", logs=prog.logs)
            c2.cmd("MULTI", logs=prog.logs)
            c1.cmd("SET", "x", "1", logs=prog.logs)
            c2.cmd("SET", "y", "2", logs=prog.logs)
            expect_eq(c1.cmd("EXEC", logs=prog.logs), ["OK"], "tx1", prog.logs())
            expect_eq(c2.cmd("EXEC", logs=prog.logs), ["OK"], "tx2", prog.logs())
            c1.cmd("MULTI", logs=prog.logs)
            c1.cmd("GET", "x", logs=prog.logs)
            c1.cmd("GET", "y", logs=prog.logs)
            expect_eq(c1.cmd("EXEC", logs=prog.logs), ["1", "2"], "tx3", prog.logs())
