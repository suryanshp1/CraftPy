"""Stage 123 — New connections receive NOAUTH until they authenticate."""
from harness import check, server
from redis_helpers import RedisClient, RespError, free_port


def test_enforce_auth():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as admin:
            admin.cmd("ACL", "SETUSER", "default", ">pw123", logs=prog.logs)
        with RedisClient(port) as unauthed:
            for cmd in (("PING",), ("GET", "k"), ("ACL", "WHOAMI")):
                res = unauthed.cmd(*cmd, logs=prog.logs)
                check(isinstance(res, RespError) and "NOAUTH" in res.message, f"Expected NOAUTH for {cmd}, got {res!r}", prog.logs())
