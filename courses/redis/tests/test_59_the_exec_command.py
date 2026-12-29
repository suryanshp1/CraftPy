"""Stage 59 — EXEC without MULTI returns an error."""
from harness import check, server
from redis_helpers import RedisClient, RespError, free_port


def test_exec_without_multi():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            res = c.cmd("EXEC", logs=prog.logs)
            check(isinstance(res, RespError) and "MULTI" in res.message, f"Expected EXEC without MULTI error, got {res!r}", prog.logs())
