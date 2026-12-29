"""Master/replica state, command propagation, handshake, and WAIT synchronization."""

from __future__ import annotations

import secrets
import socket
import threading
import time
from dataclasses import dataclass, field
from typing import Callable

from .resp import RespReader, encode_command


@dataclass
class ReplicaConn:
    sock: socket.socket
    send_lock: threading.Lock = field(default_factory=threading.Lock)
    ack_offset: int = 0
    alive: bool = True

    def send(self, data: bytes) -> bool:
        with self.send_lock:
            if not self.alive:
                return False
            try:
                self.sock.sendall(data)
                return True
            except OSError:
                self.alive = False
                return False


class ReplicationManager:
    """Tracks master replication ID, byte offset, connected replicas, and WAIT."""

    def __init__(self, role: str = "master", master_host: str | None = None, master_port: int | None = None):
        self.role = role
        self.master_host = master_host
        self.master_port = master_port
        self.replid = secrets.token_hex(20)  # 40 hex chars
        self.master_repl_offset = 0
        self.lock = threading.Lock()
        self.ack_cond = threading.Condition(self.lock)
        self.replicas: list[ReplicaConn] = []

    def info_section(self) -> str:
        with self.lock:
            lines = [
                f"role:{self.role}",
                f"master_replid:{self.replid}",
                f"master_repl_offset:{self.master_repl_offset}",
            ]
        return "\r\n".join(lines)

    def add_replica(self, sock: socket.socket) -> ReplicaConn:
        rc = ReplicaConn(sock=sock)
        with self.lock:
            self.replicas.append(rc)
        return rc

    def remove_replica(self, rc: ReplicaConn) -> None:
        with self.ack_cond:
            rc.alive = False
            if rc in self.replicas:
                self.replicas.remove(rc)
            self.ack_cond.notify_all()

    def update_ack(self, rc: ReplicaConn, offset: int) -> None:
        with self.ack_cond:
            if offset > rc.ack_offset:
                rc.ack_offset = offset
            self.ack_cond.notify_all()

    def propagate(self, args: list[bytes]) -> None:
        if self.role != "master":
            return
        payload = encode_command(*args)
        with self.lock:
            self.master_repl_offset += len(payload)
            targets = list(self.replicas)
        dead: list[ReplicaConn] = []
        for rc in targets:
            if not rc.send(payload):
                dead.append(rc)
        for rc in dead:
            self.remove_replica(rc)

    def wait(self, num_replicas: int, timeout_ms: int) -> int:
        getack_cmd = encode_command("REPLCONF", "GETACK", "*")
        with self.ack_cond:
            target_offset = self.master_repl_offset
            active = [r for r in self.replicas if r.alive]
            if not active:
                return 0
            if target_offset == 0:
                return len(active)
            count = sum(1 for r in active if r.ack_offset >= target_offset)
            if count >= num_replicas:
                return count
            targets = list(active)

        # Ask replicas for their processed offset, then advance master offset to stay byte-synced
        for rc in targets:
            rc.send(getack_cmd)
        with self.ack_cond:
            self.master_repl_offset += len(getack_cmd)

        deadline = time.monotonic() + (timeout_ms / 1000.0)
        with self.ack_cond:
            while True:
                active = [r for r in self.replicas if r.alive]
                count = sum(1 for r in active if r.ack_offset >= target_offset)
                if count >= num_replicas:
                    return count
                rem = deadline - time.monotonic()
                if rem <= 0:
                    return count
                self.ack_cond.wait(timeout=rem)


def start_replica_loop(
    repl: ReplicationManager,
    listening_port: int,
    apply_cmd: Callable[[list[bytes]], None],
) -> None:
    """Connect to master, perform PSYNC handshake, swallow RDB, and process stream."""
    if not repl.master_host or not repl.master_port:
        return
    try:
        sock = socket.create_connection((repl.master_host, repl.master_port), timeout=5)
        sock.settimeout(None)
    except OSError:
        return

    reader = RespReader(sock)
    try:
        # 1. PING
        sock.sendall(encode_command("PING"))
        if reader.read_line() is None:
            return
        # 2. REPLCONF listening-port <port>
        sock.sendall(encode_command("REPLCONF", "listening-port", str(listening_port)))
        if reader.read_line() is None:
            return
        # 3. REPLCONF capa psync2
        sock.sendall(encode_command("REPLCONF", "capa", "psync2"))
        if reader.read_line() is None:
            return
        # 4. PSYNC ? -1
        sock.sendall(encode_command("PSYNC", "?", "-1"))
        fullresync = reader.read_line()
        if fullresync is None:
            return
        # 5. Consume empty RDB payload (no trailing CRLF)
        rdb_bytes = reader.read_rdb_bulk()
        if rdb_bytes is None:
            return

        # 6. Process replicated command stream
        offset = 0
        while True:
            item = reader.read_command_with_raw()
            if item is None:
                break
            args, raw = item
            if args:
                cmd = args[0].decode("ascii", errors="ignore").upper()
                if cmd == "REPLCONF" and len(args) >= 2 and args[1].decode("ascii", errors="ignore").upper() == "GETACK":
                    sock.sendall(encode_command("REPLCONF", "ACK", str(offset)))
                else:
                    apply_cmd(args)
            offset += len(raw)
    except OSError:
        pass
    finally:
        try:
            sock.close()
        except OSError:
            pass
