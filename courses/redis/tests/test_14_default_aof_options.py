"""Stage 14 — Default AOF options via CONFIG GET."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_default_aof_options(tmp_path):
    port = free_port()
    with server("--port", port, "--dir", str(tmp_path), port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("CONFIG", "GET", "appendonly", logs=prog.logs), ["appendonly", "no"], "appendonly", prog.logs())
            expect_eq(
                c.cmd("CONFIG", "GET", "appenddirname", logs=prog.logs),
                ["appenddirname", "appendonlydir"],
                "appenddirname",
                prog.logs(),
            )
            expect_eq(
                c.cmd("CONFIG", "GET", "appendfilename", logs=prog.logs),
                ["appendfilename", "appendonly.aof"],
                "appendfilename",
                prog.logs(),
            )
            expect_eq(
                c.cmd("CONFIG", "GET", "appendfsync", logs=prog.logs),
                ["appendfsync", "everysec"],
                "appendfsync",
                prog.logs(),
            )
