"""Stage 25 — INFO replication reports role:master."""
from harness import check, server
from redis_helpers import RedisClient, free_port


def test_info_master_role():
    port = free_port()
    with server("--port", port, port=port) as prog:
        with RedisClient(port) as c:
            info = c.cmd("INFO", "replication", logs=prog.logs)
            check("role:master" in info, f"Expected role:master in INFO output, got: {info!r}", prog.logs())
