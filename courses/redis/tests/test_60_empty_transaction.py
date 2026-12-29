"""Stage 60 — Empty transaction returns empty array *0\r\n."""
from harness import check, expect_eq, server
from redis_helpers import RedisClient, RespError, free_port


def test_empty_transaction():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("MULTI", logs=prog.logs), "OK", "MULTI", prog.logs())
            expect_eq(c.cmd("EXEC", logs=prog.logs), [], "empty EXEC", prog.logs())
            res = c.cmd("EXEC", logs=prog.logs)
            check(isinstance(res, RespError), "second EXEC should fail", prog.logs())
