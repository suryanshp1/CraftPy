"""Stage 122 — AUTH accepts valid credentials and rejects wrong passwords."""
from harness import check, expect_eq, server
from redis_helpers import RedisClient, RespError, free_port


def test_auth_command():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            c.cmd("ACL", "SETUSER", "default", ">hunter2", logs=prog.logs)
            bad = c.cmd("AUTH", "default", "wrong", logs=prog.logs)
            check(isinstance(bad, RespError) and "WRONGPASS" in bad.message, f"Expected WRONGPASS, got {bad!r}", prog.logs())
            expect_eq(c.cmd("AUTH", "default", "hunter2", logs=prog.logs), "OK", "valid AUTH", prog.logs())
