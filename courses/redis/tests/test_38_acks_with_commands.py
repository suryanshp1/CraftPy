"""Stage 38 — Replica tracks exact byte offsets in REPLCONF ACK replies."""
import socket
import threading
from harness import expect_eq, server
from redis_helpers import RedisClient, build_rdb, encode_command, free_port


def test_replica_ack_with_commands():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.bind(("127.0.0.1", 0))
    srv.listen(4)
    srv.settimeout(3.0)
    mport = srv.getsockname()[1]
    acks = []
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
            cmd1 = encode_command("PING")
            getack = encode_command("REPLCONF", "GETACK", "*")
            conn.sendall(cmd1 + getack)
            acks.append(c.read_resp())
            cmd2 = encode_command("SET", "foo", "1")
            conn.sendall(cmd2 + getack)
            acks.append(c.read_resp())
            conn.close()
        except Exception:
            pass
        finally:
            done.set()

    threading.Thread(target=master_fn, daemon=True).start()
    try:
        with server("--port", rport, "--replicaof", f"127.0.0.1 {mport}", port=rport) as prog:
            done.wait(timeout=3.0)
            off1 = len(encode_command("PING"))
            off2 = off1 + len(encode_command("REPLCONF", "GETACK", "*")) + len(encode_command("SET", "foo", "1"))
            expect_eq(
                acks,
                [["REPLCONF", "ACK", str(off1)], ["REPLCONF", "ACK", str(off2)]],
                "incremental ACK offsets",
                prog.logs(),
            )
    finally:
        srv.close()
