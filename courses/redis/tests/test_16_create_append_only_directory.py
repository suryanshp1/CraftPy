"""Stage 16 — Create append-only directory when appendonly=yes."""
import os
from harness import check, server
from redis_helpers import free_port


def test_create_aof_directory(tmp_path):
    port = free_port()
    with server(
        "--port", port,
        "--dir", str(tmp_path),
        "--appendonly", "yes",
        "--appenddirname", "aof_dir",
        port=port,
    ) as prog:
        check(os.path.isdir(tmp_path / "aof_dir"), "Expected append-only directory to be created", prog.logs())
