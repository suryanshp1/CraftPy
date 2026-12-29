"""Stage 41 — WAIT counts replicas that acknowledge propagated write commands."""
from harness import expect_eq, server
from redis_helpers import RedisClient, encode_command, free_port


def test_wait_multiple_commands():
    mport = free_port()
    r1port = free_port()
    r2port = free_port()
    with (
        server("--port", mport, port=mport) as mprog,
        server("--port", r1port, "--replicaof", f"127.0.0.1 {mport}", port=r1port),
        server("--port", r2port, "--replicaof", f"127.0.0.1 {mport}", port=r2port),
    ):
        with RedisClient(mport) as mc:
            # Give replicas a moment to finish PSYNC handshake
            import time
            time.sleep(0.2)
            mc.cmd("SET", "a", "1", logs=mprog.logs)
            mc.cmd("SET", "b", "2", logs=mprog.logs)
            expect_eq(mc.cmd("WAIT", "2", "1000", logs=mprog.logs), 2, "WAIT 2 after 2 writes", mprog.logs())
            mc.cmd("SET", "c", "3", logs=mprog.logs)
            expect_eq(mc.cmd("WAIT", "2", "1000", logs=mprog.logs), 2, "WAIT 2 after 3rd write", mprog.logs())
