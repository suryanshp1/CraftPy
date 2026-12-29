"""Stage 8 — RDB file config: --dir, --dbfilename, and CONFIG GET."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_rdb_config_get(tmp_path):
    port = free_port()
    with server("--port", port, "--dir", str(tmp_path), "--dbfilename", "custom.rdb", port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("CONFIG", "GET", "dir", logs=prog.logs), ["dir", str(tmp_path)], "CONFIG GET dir", prog.logs())
            expect_eq(
                c.cmd("CONFIG", "GET", "dbfilename", logs=prog.logs),
                ["dbfilename", "custom.rdb"],
                "CONFIG GET dbfilename",
                prog.logs(),
            )
