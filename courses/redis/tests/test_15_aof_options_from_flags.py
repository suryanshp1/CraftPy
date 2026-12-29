"""Stage 15 — AOF options configured from CLI flags."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_aof_options_from_flags(tmp_path):
    port = free_port()
    with server(
        "--port", port,
        "--dir", str(tmp_path),
        "--appendonly", "yes",
        "--appenddirname", "myaof",
        "--appendfilename", "custom.aof",
        "--appendfsync", "always",
        port=port,
    ) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("CONFIG", "GET", "appendonly", logs=prog.logs), ["appendonly", "yes"], "appendonly", prog.logs())
            expect_eq(c.cmd("CONFIG", "GET", "appenddirname", logs=prog.logs), ["appenddirname", "myaof"], "appenddirname", prog.logs())
            expect_eq(c.cmd("CONFIG", "GET", "appendfilename", logs=prog.logs), ["appendfilename", "custom.aof"], "appendfilename", prog.logs())
            expect_eq(c.cmd("CONFIG", "GET", "appendfsync", logs=prog.logs), ["appendfsync", "always"], "appendfsync", prog.logs())
