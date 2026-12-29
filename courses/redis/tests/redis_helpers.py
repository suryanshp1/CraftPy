"""Shared RESP2 client, server fixtures, and binary RDB builders for Redis stage tests."""

from __future__ import annotations

import os
import socket
import struct
import time
from typing import Any

from harness import fail, free_port, recv_exact

DEFAULT_PORT = 6379


class RespError:
    """Represents a RESP2 error reply (-ERR ...)."""

    def __init__(self, message: str):
        self.message = message

    def __repr__(self) -> str:
        return f"RespError({self.message!r})"

    def __eq__(self, other: object) -> bool:
        return isinstance(other, RespError) and self.message == other.message


class NullArray:
    """Represents a RESP2 null array (*-1\\r\\n)."""

    def __repr__(self) -> str:
        return "NullArray()"

    def __eq__(self, other: object) -> bool:
        return isinstance(other, NullArray)


NULL_ARRAY = NullArray()


def encode_command(*args: Any) -> bytes:
    parts = [f"*{len(args)}\r\n".encode("ascii")]
    for arg in args:
        data = arg if isinstance(arg, bytes) else str(arg).encode("utf-8")
        parts.append(f"${len(data)}\r\n".encode("ascii") + data + b"\r\n")
    return b"".join(parts)


class RedisClient:
    """Minimal real-TCP RESP2 client for testing."""

    def __init__(self, port: int = DEFAULT_PORT, host: str = "127.0.0.1", timeout: float = 5.0):
        self.host = host
        self.port = port
        self.timeout = timeout
        self.sock = socket.create_connection((host, port), timeout=timeout)
        self.sock.settimeout(timeout)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.buf = bytearray()

    def close(self) -> None:
        try:
            self.sock.close()
        except OSError:
            pass

    def __enter__(self) -> "RedisClient":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    def _fill(self, n: int = 1, logs=None) -> None:
        while len(self.buf) < n:
            try:
                chunk = self.sock.recv(65536)
            except socket.timeout:
                fail(
                    f"Timed out waiting for response bytes from Redis server on port {self.port}. "
                    f"Buffered so far: {bytes(self.buf)!r}",
                    logs() if callable(logs) else logs,
                )
            if not chunk:
                fail(
                    f"Server on port {self.port} closed connection unexpectedly. "
                    f"Buffered so far: {bytes(self.buf)!r}",
                    logs() if callable(logs) else logs,
                )
            self.buf.extend(chunk)

    def read_line(self, logs=None) -> bytes:
        while True:
            idx = self.buf.find(b"\r\n")
            if idx != -1:
                line = bytes(self.buf[:idx])
                del self.buf[: idx + 2]
                return line
            self._fill(len(self.buf) + 1, logs=logs)

    def read_exact(self, n: int, logs=None) -> bytes:
        self._fill(n, logs=logs)
        out = bytes(self.buf[:n])
        del self.buf[:n]
        return out

    def read_resp(self, logs=None, timeout: float | None = None) -> Any:
        old_timeout = self.sock.gettimeout()
        if timeout is not None:
            self.sock.settimeout(timeout)
        try:
            line = self.read_line(logs=logs)
            if not line:
                fail("Received empty RESP line", logs() if callable(logs) else logs)
            prefix = line[:1]
            rest = line[1:]
            if prefix == b"+":
                return rest.decode("utf-8", errors="replace")
            if prefix == b"-":
                return RespError(rest.decode("utf-8", errors="replace"))
            if prefix == b":":
                return int(rest)
            if prefix == b"$":
                length = int(rest)
                if length == -1:
                    return None
                data = self.read_exact(length + 2, logs=logs)
                if data[-2:] != b"\r\n":
                    fail(f"Bulk string missing trailing CRLF: {data!r}", logs() if callable(logs) else logs)
                return data[:length].decode("utf-8", errors="replace")
            if prefix == b"*":
                count = int(rest)
                if count == -1:
                    return NULL_ARRAY
                return [self.read_resp(logs=logs, timeout=timeout) for _ in range(count)]
            fail(f"Unknown RESP2 type prefix in line: {line!r}", logs() if callable(logs) else logs)
        finally:
            if timeout is not None:
                self.sock.settimeout(old_timeout)

    def read_resp_bytes(self, logs=None) -> Any:
        """Like read_resp but returns bytes for bulk strings (useful for bitmaps)."""
        line = self.read_line(logs=logs)
        prefix, rest = line[:1], line[1:]
        if prefix == b"+":
            return rest.decode("utf-8", errors="replace")
        if prefix == b"-":
            return RespError(rest.decode("utf-8", errors="replace"))
        if prefix == b":":
            return int(rest)
        if prefix == b"$":
            length = int(rest)
            if length == -1:
                return None
            data = self.read_exact(length + 2, logs=logs)
            return data[:length]
        if prefix == b"*":
            count = int(rest)
            if count == -1:
                return NULL_ARRAY
            return [self.read_resp_bytes(logs=logs) for _ in range(count)]
        fail(f"Unknown RESP2 type prefix in line: {line!r}", logs() if callable(logs) else logs)

    def read_raw_command(self, logs=None) -> list[str]:
        return self.read_resp(logs=logs)

    def send_raw(self, data: bytes) -> None:
        self.sock.sendall(data)

    def cmd(self, *args: Any, logs=None, timeout: float | None = None) -> Any:
        self.send_raw(encode_command(*args))
        return self.read_resp(logs=logs, timeout=timeout)

    def cmd_bytes(self, *args: Any, logs=None) -> Any:
        self.send_raw(encode_command(*args))
        return self.read_resp_bytes(logs=logs)

    def read_rdb_bulk(self, logs=None) -> bytes:
        line = self.read_line(logs=logs)
        if not line.startswith(b"$"):
            fail(f"Expected RDB bulk header '$<len>', got {line!r}", logs() if callable(logs) else logs)
        length = int(line[1:])
        return self.read_exact(length, logs=logs)


def send_and_read_raw(port: int, payload: bytes, timeout: float = 2.0) -> bytes:
    with socket.create_connection(("127.0.0.1", port), timeout=timeout) as s:
        s.settimeout(timeout)
        s.sendall(payload)
        return s.recv(4096)


# --------------------------------------------------------------------------- #
# RDB binary fixture builder
# --------------------------------------------------------------------------- #
def _rdb_len(n: int) -> bytes:
    if n < 0x40:
        return bytes([n])
    if n < 0x4000:
        return bytes([0x40 | (n >> 8), n & 0xFF])
    return b"\x80" + struct.pack(">I", n)


def _rdb_str(s: str | bytes) -> bytes:
    b = s.encode("utf-8") if isinstance(s, str) else s
    return _rdb_len(len(b)) + b


def build_rdb(entries: list[tuple[str, str, int | None]]) -> bytes:
    """Build a valid Redis RDB v0011 file containing (key, value, expiry_ms_or_None) string entries."""
    out = bytearray(b"REDIS0011")
    out.append(0xFA)
    out.extend(_rdb_str("redis-ver"))
    out.extend(_rdb_str("7.2.0"))
    out.append(0xFE)
    out.extend(_rdb_len(0))
    out.append(0xFB)
    out.extend(_rdb_len(len(entries)))
    out.extend(_rdb_len(sum(1 for _, _, e in entries if e is not None)))
    for key, val, exp_ms in entries:
        if exp_ms is not None:
            out.append(0xFC)
            out.extend(struct.pack("<Q", int(exp_ms)))
        out.append(0x00)  # string type
        out.extend(_rdb_str(key))
        out.extend(_rdb_str(val))
    out.append(0xFF)
    out.extend(b"\x00" * 8)  # dummy CRC64
    return bytes(out)


def write_rdb(directory: str, filename: str, entries: list[tuple[str, str, int | None]]) -> str:
    path = os.path.join(directory, filename)
    with open(path, "wb") as f:
        f.write(build_rdb(entries))
    return path


def wait_until(pred, timeout: float = 2.0, interval: float = 0.02) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if pred():
            return True
        time.sleep(interval)
    return pred()


def parse_aof_commands(path: str) -> list[list[str]]:
    with open(path, "rb") as f:
        data = f.read()
    cmds = []
    pos = 0
    while pos < len(data):
        if data[pos : pos + 1] != b"*":
            break
        nl = data.find(b"\r\n", pos)
        if nl == -1:
            break
        count = int(data[pos + 1 : nl])
        pos = nl + 2
        args = []
        for _ in range(count):
            assert data[pos : pos + 1] == b"$"
            nl2 = data.find(b"\r\n", pos)
            length = int(data[pos + 1 : nl2])
            pos = nl2 + 2
            args.append(data[pos : pos + length].decode("utf-8", errors="replace"))
            pos += length + 2
        cmds.append(args)
    return cmds


__all__ = [
    "DEFAULT_PORT",
    "RespError",
    "NULL_ARRAY",
    "encode_command",
    "RedisClient",
    "send_and_read_raw",
    "build_rdb",
    "write_rdb",
    "wait_until",
    "parse_aof_commands",
    "free_port",
]
