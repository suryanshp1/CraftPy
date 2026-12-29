"""Stage 120 — Default user initially has an empty passwords list."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_acl_passwords_property():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            res = c.cmd("ACL", "GETUSER", "default", logs=prog.logs)
            info = dict(zip(res[0::2], res[1::2]))
            expect_eq(info["passwords"], [], "initial passwords list", prog.logs())
