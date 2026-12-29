"""Stage 117 — ACL WHOAMI returns "default"."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_acl_whoami():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("ACL", "WHOAMI", logs=prog.logs), "default", "ACL WHOAMI", prog.logs())
