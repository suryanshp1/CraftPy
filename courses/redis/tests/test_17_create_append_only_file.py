"""Stage 17 — Create incremental append-only file on startup."""
import os
from harness import check, server
from redis_helpers import free_port


def test_create_aof_file(tmp_path):
    port = free_port()
    with server(
        "--port", port,
        "--dir", str(tmp_path),
        "--appendonly", "yes",
        "--appenddirname", "appendonlydir",
        "--appendfilename", "appendonly.aof",
        port=port,
    ) as prog:
        incr_path = tmp_path / "appendonlydir" / "appendonly.aof.1.incr.aof"
        check(os.path.isfile(incr_path), f"Expected AOF incr file at {incr_path}", prog.logs())
