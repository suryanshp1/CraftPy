"""Stage 28 — Replica sends PING as handshake step 1/3."""
import socket
import threading
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_replica_sends_ping():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.bind(("127.0.0.1", 0))
    srv.listen(4)
    srv.settimeout(3.0)
    mport = srv.getsockname()[1]
    seen = []
    done = threading.Event()

    def master_fn():
        try:
            conn, _ = srv.accept()
            c = RedisClient.__new__(RedisClient)
            c.sock = conn
            c.port = mport
            c.buf = bytearray()
            seen.append(c.read_resp())
            conn.sendall(b"+PONG\r\n")
            conn.close()
        except Exception:
            pass
        finally:
            done.set()

    threading.Thread(target=master_fn, daemon=True).start()
    rport = free_port()
    try:
        with server("--port", rport, "--replicaof", f"127.0.0.1 {mport}", port=rport) as prog:
            done.wait(timeout=3.0)
            expect_eq(seen[0] if seen else None, ["PING"], "first handshake command", prog.logs())
    finally:
        srv.close()
