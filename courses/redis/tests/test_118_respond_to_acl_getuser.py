"""Stage 118 — ACL GETUSER default returns a key-value array with flags and passwords."""
from harness import check, server
from redis_helpers import RedisClient, free_port


def test_acl_getuser():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            res = c.cmd("ACL", "GETUSER", "default", logs=prog.logs)
            check(isinstance(res, list) and len(res) >= 4 and len(res) % 2 == 0, f"Invalid ACL GETUSER reply: {res!r}", prog.logs())
            keys = res[0::2]
            check("flags" in keys and "passwords" in keys, f"Missing flags/passwords in {res!r}", prog.logs())
