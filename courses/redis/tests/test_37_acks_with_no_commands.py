"""Stage 37 — Replica answers REPLCONF GETACK * with offset 0 when no commands arrived."""
import socket
import threading
from harness import expect_eq, server
from redis_helpers import RedisClient, build_rdb, encode_command, free_port


def test_replica_ack_no_commands():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.bind(("127.0.0.1", 0))
    srv.listen(4)
    srv.settimeout(3.0)
    mport = srv.getsockname()[1]
    ack_reply = []
    done = threading.Event()
    rport = free_port()

    def master_fn():
        try:
            conn, _ = srv.accept()
            c = RedisClient.__new__(RedisClient)
            c.sock = conn
            c.port = mport
            c.buf = bytearray()
            c.read_resp(); conn.sendall(b"+PONG\r\n")
            c.read_resp(); conn.sendall(b"+OK\r\n")
            c.read_resp(); conn.sendall(b"+OK\r\n")
            c.read_resp()
            rdb = build_rdb([])
            conn.sendall(b"+FULLRESYNC " + b"a"*40 + b" 0\r\n" + f"${len(rdb)}\r\n".encode() + rdb)
            conn.sendall(encode_command("REPLCONF", "GETACK", "*"))
            ack_reply.append(c.read_resp())
            conn.close()
        except Exception:
            pass
        finally:
            done.set()

    threading.Thread(target=master_fn, daemon=True).start()
    try:
        with server("--port", rport, "--replicaof", f"127.0.0.1 {mport}", port=rport) as prog:
            done.wait(timeout=3.0)
            expect_eq(ack_reply[0] if ack_reply else None, ["REPLCONF", "ACK", "0"], "ACK with no commands", prog.logs())
    finally:
        srv.close()
