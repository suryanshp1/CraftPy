"""Stage 63 — DISCARD aborts a transaction without executing queued commands."""
from harness import check, expect_eq, server
from redis_helpers import RedisClient, RespError, free_port


def test_discard_transaction():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            err = c.cmd("DISCARD", logs=prog.logs)
            check(isinstance(err, RespError) and "MULTI" in err.message, "DISCARD without MULTI", prog.logs())
            c.cmd("MULTI", logs=prog.logs)
            c.cmd("SET", "nope", "1", logs=prog.logs)
            expect_eq(c.cmd("DISCARD", logs=prog.logs), "OK", "DISCARD", prog.logs())
            expect_eq(c.cmd("GET", "nope", logs=prog.logs), None, "discarded SET not applied", prog.logs())
