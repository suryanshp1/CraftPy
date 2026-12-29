"""Stage 36 — End-to-end command processing on a live replica."""
from harness import check, server
from redis_helpers import RedisClient, free_port, wait_until


def test_replica_command_processing():
    mport = free_port()
    rport = free_port()
    with server("--port", mport, port=mport) as mprog, server("--port", rport, "--replicaof", f"127.0.0.1 {mport}", port=rport) as rprog:
        with RedisClient(mport) as mc, RedisClient(rport) as rc:
            # Wait for replica handshake to complete by retrying propagation check
            mc.cmd("SET", "hello", "world", logs=mprog.logs)
            ok = wait_until(lambda: rc.cmd("GET", "hello", logs=rprog.logs) == "world", timeout=2.0)
            check(ok, "Replica did not apply replicated SET hello world", rprog.logs())
