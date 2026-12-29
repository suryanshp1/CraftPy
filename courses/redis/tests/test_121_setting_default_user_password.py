"""Stage 121 — ACL SETUSER default >password hashes with SHA-256 and clears nopass."""
import hashlib
from harness import check, expect_eq, server
from redis_helpers import RedisClient, free_port


def test_acl_setuser_password():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("ACL", "SETUSER", "default", ">secret", logs=prog.logs), "OK", "ACL SETUSER", prog.logs())
            res = c.cmd("ACL", "GETUSER", "default", logs=prog.logs)
            info = dict(zip(res[0::2], res[1::2]))
            expected_hash = hashlib.sha256(b"secret").hexdigest()
            check("nopass" not in info["flags"], f"nopass should be removed: {info['flags']!r}", prog.logs())
            expect_eq(info["passwords"], [expected_hash], "SHA-256 password hash", prog.logs())
