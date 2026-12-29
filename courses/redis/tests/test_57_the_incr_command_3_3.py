"""Stage 57 — INCR returns an error when value is not an integer."""
from harness import check, server
from redis_helpers import RedisClient, RespError, free_port


def test_incr_non_integer():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("SET", "name", "alice", logs=prog.logs)
            res = c.cmd("INCR", "name", logs=prog.logs)
            check(isinstance(res, RespError) and "integer" in res.message.lower(), f"Expected integer error, got {res!r}", prog.logs())
