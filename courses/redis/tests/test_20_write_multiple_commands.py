"""Stage 20 — Write multiple commands sequentially to the AOF file."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port, parse_aof_commands


def test_aof_write_multiple_commands(tmp_path):
    port = free_port()
    with server(
        "--port", port,
        "--dir", str(tmp_path),
        "--appendonly", "yes",
        "--appendfsync", "always",
        port=port,
    ) as prog:
        with RedisClient(port) as c:
            c.cmd("SET", "k1", "v1", logs=prog.logs)
            c.cmd("SET", "k2", "v2", logs=prog.logs)
            c.cmd("SET", "k1", "v3", logs=prog.logs)
        incr_path = tmp_path / "appendonlydir" / "appendonly.aof.1.incr.aof"
        cmds = parse_aof_commands(str(incr_path))
        expect_eq(
            cmds,
            [["SET", "k1", "v1"], ["SET", "k2", "v2"], ["SET", "k1", "v3"]],
            "AOF commands",
            prog.logs(),
        )
