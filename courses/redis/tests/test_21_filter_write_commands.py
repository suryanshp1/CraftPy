"""Stage 21 — Filter out read-only commands when appending to the AOF file."""
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port, parse_aof_commands


def test_aof_filter_write_commands(tmp_path):
    port = free_port()
    with server(
        "--port", port,
        "--dir", str(tmp_path),
        "--appendonly", "yes",
        "--appendfsync", "always",
        port=port,
    ) as prog:
        with RedisClient(port) as c:
            c.cmd("PING", logs=prog.logs)
            c.cmd("ECHO", "hi", logs=prog.logs)
            c.cmd("SET", "alpha", "1", logs=prog.logs)
            c.cmd("GET", "alpha", logs=prog.logs)
            c.cmd("KEYS", "*", logs=prog.logs)
            c.cmd("SET", "beta", "2", logs=prog.logs)
        incr_path = tmp_path / "appendonlydir" / "appendonly.aof.1.incr.aof"
        cmds = parse_aof_commands(str(incr_path))
        expect_eq(cmds, [["SET", "alpha", "1"], ["SET", "beta", "2"]], "filtered AOF commands", prog.logs())
