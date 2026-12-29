"""Stage 22 — Replay a single command from the AOF file on startup."""
from harness import expect_eq, server
from redis_helpers import RedisClient, encode_command, free_port


def test_aof_replay_single_command(tmp_path):
    aof_dir = tmp_path / "appendonlydir"
    aof_dir.mkdir()
    (aof_dir / "appendonly.aof.manifest").write_text("file appendonly.aof.1.incr.aof seq 1 type i\n", encoding="utf-8")
    (aof_dir / "appendonly.aof.1.incr.aof").write_bytes(encode_command("SET", "replayed", "yes"))
    port = free_port()
    with server("--port", port, "--dir", str(tmp_path), "--appendonly", "yes", port=port) as prog:
        with RedisClient(port) as c:
            expect_eq(c.cmd("GET", "replayed", logs=prog.logs), "yes", "replayed value", prog.logs())
