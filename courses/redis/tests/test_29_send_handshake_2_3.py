"""Stage 29 — Replica sends REPLCONF listening-port and capa psync2 (step 2/3)."""
import socket
import threading
from harness import expect_eq, server
from redis_helpers import RedisClient, free_port


def test_replica_sends_replconf():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.bind(("127.0.0.1", 0))
    srv.listen(4)
    srv.settimeout(3.0)
    mport = srv.getsockname()[1]
    seen = []
    done = threading.Event()
    rport = free_port()

    def master_fn():
        try:
            conn, _ = srv.accept()
            c = RedisClient.__new__(RedisClient)
            c.sock = conn
            c.port = mport
            c.buf = bytearray()
            seen.append(c.read_resp())
            conn.sendall(b"+PONG\r\n")
            seen.append(c.read_resp())
            conn.sendall(b"+OK\r\n")
            seen.append(c.read_resp())
            conn.sendall(b"+OK\r\n")
            conn.close()
        except Exception:
            pass
        finally:
            done.set()

    threading.Thread(target=master_fn, daemon=True).start()
    try:
        with server("--port", rport, "--replicaof", f"127.0.0.1 {mport}", port=rport) as prog:
            done.wait(timeout=3.0)
            expect_eq(
                seen,
                [["PING"], ["REPLCONF", "listening-port", str(rport)], ["REPLCONF", "capa", "psync2"]],
                "handshake step 2/3 commands",
                prog.logs(),
            )
    finally:
        srv.close()
