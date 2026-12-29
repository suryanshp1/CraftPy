"""Stage 18 — Create AOF manifest file referencing the incremental AOF file."""
from harness import check, server
from redis_helpers import free_port


def test_create_aof_manifest(tmp_path):
    port = free_port()
    with server(
        "--port", port,
        "--dir", str(tmp_path),
        "--appendonly", "yes",
        "--appenddirname", "appendonlydir",
        "--appendfilename", "appendonly.aof",
        port=port,
    ) as prog:
        manifest = tmp_path / "appendonlydir" / "appendonly.aof.manifest"
        check(manifest.is_file(), f"Expected manifest file at {manifest}", prog.logs())
        content = manifest.read_text(encoding="utf-8")
        check("appendonly.aof.1.incr.aof" in content, f"Manifest missing incr filename: {content!r}", prog.logs())
        check("seq 1" in content and "type i" in content, f"Manifest missing seq/type metadata: {content!r}", prog.logs())
