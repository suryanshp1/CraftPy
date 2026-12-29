"""Stage 87 — Subscribed mode rejects disallowed commands like SET/GET/ECHO."""
from harness import check, server
from redis_helpers import RedisClient, RespError, free_port


def test_subscribed_mode_restrictions():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("SUBSCRIBE", "chan", logs=prog.logs)
            for bad in (("ECHO", "hi"), ("SET", "a", "1"), ("GET", "a")):
                res = c.cmd(*bad, logs=prog.logs)
                check(isinstance(res, RespError) and "only" in res.message.lower(), f"Expected subscribed mode error for {bad}, got {res!r}", prog.logs())
