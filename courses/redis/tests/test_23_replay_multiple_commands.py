"""Stage 23 — Replay multiple commands in order from the AOF file on startup."""
from harness import expect_eq, server
from redis_helpers import RedisClient, encode_command, free_port


def test_aof_replay_multiple_commands(tmp_path):
    aof_dir = tmp_path / "appendonlydir"
    aof_dir.mkdir()
    (aof_dir / "appendonly.aof.manifest").write_text("file appendonly.aof.1.incr.aof seq 1 type i\n", encoding="utf-8")
    data = b"".join([
        encode_command("SET", "a", "1"),
        encode_command("SET", "b", "2"),
        encode_command("SET", "a", "3"),
        encode_command("INCR", "counter"),
        encode_command("INCR", "counter"),
    ])
    (aof_dir / "appendonly.aof.1.incr.aof").write_bytes(data)
    port = free_port()
    with server("--port", port, "--dir", str(tmp_path), "--appendonly", "yes", port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("GET", "a", logs=prog.logs), "3", "overwritten key a", prog.logs())
            expect_eq(c.cmd("GET", "b", logs=prog.logs), "2", "key b", prog.logs())
            expect_eq(c.cmd("GET", "counter", logs=prog.logs), "2", "replayed counter", prog.logs())
