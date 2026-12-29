"""Stage 19 — Write a single mutating command to the AOF file in RESP2 format."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port, parse_aof_commands


def test_aof_write_single_command(tmp_path):
    port = free_port()
    with server(
        "--port", port,
        "--dir", str(tmp_path),
        "--appendonly", "yes",
        "--appendfsync", "always",
        port=port,
    ) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("SET", "foo", "bar", logs=prog.logs), "OK", "SET", prog.logs())
        incr_path = tmp_path / "appendonlydir" / "appendonly.aof.1.incr.aof"
        cmds = parse_aof_commands(str(incr_path))
        expect_eq(cmds, [["SET", "foo", "bar"]], "AOF commands", prog.logs())
