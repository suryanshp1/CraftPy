"""Stage 119 — Default user initially has the nopass flag."""
from harness import check, server
from redis_helpers import RedisClient, free_port


def test_acl_nopass_flag():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            res = c.cmd("ACL", "GETUSER", "default", logs=prog.logs)
            info = dict(zip(res[0::2], res[1::2]))
            check("nopass" in info["flags"], f"Expected nopass in flags: {info['flags']!r}", prog.logs())
