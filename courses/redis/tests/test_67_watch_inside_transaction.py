"""Stage 67 — WATCH inside MULTI returns an error."""
from harness import check, server
from redis_helpers import RedisClient, RespError, free_port


def test_watch_inside_multi():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("MULTI", logs=prog.logs)
            res = c.cmd("WATCH", "k", logs=prog.logs)
            check(isinstance(res, RespError) and "MULTI" in res.message, f"Expected WATCH inside MULTI error, got {res!r}", prog.logs())
            c.cmd("DISCARD", logs=prog.logs)
