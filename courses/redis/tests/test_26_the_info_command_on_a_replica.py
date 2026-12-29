"""Stage 26 — INFO replication reports role:slave when --replicaof is passed."""
import socket
import threading
from harness import check, server
from redis_helpers import RedisClient, free_port


def test_info_replica_role():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.bind(("127.0.0.1", 0))
    srv.listen(4)
    mport = srv.getsockname()[1]
    srv.settimeout(2.0)

    def ignore_master():
        try:
            conn, _ = srv.accept()
            conn.close()
        except OSError:
            pass

    t = threading.Thread(target=ignore_master, daemon=True)
    t.start()
    rport = free_port()
    try:
        with server("--port", rport, "--replicaof", f"127.0.0.1 {mport}", port=rport) as prog:
            with RedisClient(rport) as c:
                info = c.cmd("INFO", "replication", logs=prog.logs)
                check("role:slave" in info, f"Expected role:slave in INFO output, got: {info!r}", prog.logs())
    finally:
        srv.close()
