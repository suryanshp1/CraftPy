"""RESP2 protocol encoder and incremental decoder."""

from __future__ import annotations

import socket
from typing import Any


class RespError(Exception):
    """Represents a RESP error reply."""


class SimpleString:
    """Wrapper to distinguish RESP simple strings (+OK) from bulk strings ($2\\r\\nOK)."""

    __slots__ = ("value",)

    def __init__(self, value: str):
        self.value = value

    def __repr__(self) -> str:
        return f"SimpleString({self.value!r})"


class NullArray:
    """RESP2 null array (*-1\\r\\n)."""


NULL_ARRAY = NullArray()


def encode(value: Any) -> bytes:
    """Encode a Python value into RESP2 wire bytes."""
    if value is None:
        return b"$-1\r\n"
    if isinstance(value, NullArray):
        return b"*-1\r\n"
    if isinstance(value, SimpleString):
        return f"+{value.value}\r\n".encode("utf-8")
    if isinstance(value, RespError):
        return f"-{value}\r\n".encode("utf-8")
    if isinstance(value, bool):
        return f":{1 if value else 0}\r\n".encode("utf-8")
    if isinstance(value, int):
        return f":{value}\r\n".encode("utf-8")
    if isinstance(value, bytes):
        return f"${len(value)}\r\n".encode("ascii") + value + b"\r\n"
    if isinstance(value, str):
        data = value.encode("utf-8")
        return f"${len(data)}\r\n".encode("ascii") + data + b"\r\n"
    if isinstance(value, (list, tuple)):
        parts = [f"*{len(value)}\r\n".encode("ascii")]
        for item in value:
            parts.append(encode(item))
        return b"".join(parts)
    raise TypeError(f"Cannot encode type {type(value).__name__} as RESP2")


def encode_command(*args: Any) -> bytes:
    """Encode a command as a RESP2 array of bulk strings."""
    parts = [f"*{len(args)}\r\n".encode("ascii")]
    for arg in args:
        data = arg if isinstance(arg, bytes) else str(arg).encode("utf-8")
        parts.append(f"${len(data)}\r\n".encode("ascii") + data + b"\r\n")
    return b"".join(parts)


class RespReader:
    """Buffered incremental RESP2 reader over a TCP socket."""

    def __init__(self, sock: socket.socket):
        self.sock = sock
        self.buf = bytearray()

    def _fill(self, min_bytes: int = 1) -> bool:
        while len(self.buf) < min_bytes:
            chunk = self.sock.recv(65536)
            if not chunk:
                return False
            self.buf.extend(chunk)
        return True

    def read_line(self) -> bytes | None:
        while True:
            idx = self.buf.find(b"\r\n")
            if idx != -1:
                line = bytes(self.buf[:idx])
                del self.buf[: idx + 2]
                return line
            chunk = self.sock.recv(65536)
            if not chunk:
                return None
            self.buf.extend(chunk)

    def read_exact(self, n: int) -> bytes | None:
        if not self._fill(n):
            return None
        data = bytes(self.buf[:n])
        del self.buf[:n]
        return data

    def read_rdb_bulk(self) -> bytes | None:
        """Read a length-prefixed RDB payload ($<len>\\r\\n<bytes>) with NO trailing CRLF."""
        line = self.read_line()
        if line is None or not line.startswith(b"$"):
            return None
        length = int(line[1:])
        return self.read_exact(length)

    def read_value(self) -> Any:
        """Read one RESP2 value. Returns None on clean EOF."""
        line = self.read_line()
        if line is None:
            return None
        if not line:
            return None
        prefix = line[:1]
        rest = line[1:]
        if prefix == b"+":
            return SimpleString(rest.decode("utf-8", errors="replace"))
        if prefix == b"-":
            return RespError(rest.decode("utf-8", errors="replace"))
        if prefix == b":":
            return int(rest)
        if prefix == b"$":
            length = int(rest)
            if length == -1:
                return None
            data = self.read_exact(length + 2)
            if data is None:
                return None
            return data[:length]
        if prefix == b"*":
            count = int(rest)
            if count == -1:
                return NULL_ARRAY
            items = []
            for _ in range(count):
                item = self.read_value()
                items.append(item)
            return items
        # Inline command fallback (e.g., telnet "PING\r\n")
        parts = line.decode("utf-8", errors="replace").split()
        return [p.encode("utf-8") for p in parts]

    def read_command_with_raw(self) -> tuple[list[bytes], bytes] | None:
        """Read one RESP2 array command and return (args_as_bytes, raw_wire_bytes)."""
        raw_parts: list[bytes] = []

        def _line() -> bytes | None:
            line = self.read_line()
            if line is None:
                return None
            raw_parts.append(line + b"\r\n")
            return line

        def _exact(n: int) -> bytes | None:
            data = self.read_exact(n)
            if data is None:
                return None
            raw_parts.append(data)
            return data

        first = _line()
        if first is None:
            return None
        if not first:
            return None
        if not first.startswith(b"*"):
            args = [p.encode("utf-8") for p in first.decode("utf-8", errors="replace").split()]
            return args, first + b"\r\n"
        count = int(first[1:])
        args: list[bytes] = []
        for _ in range(count):
            hdr = _line()
            if hdr is None:
                return None
            if hdr.startswith(b"$"):
                length = int(hdr[1:])
                if length == -1:
                    args.append(b"")
                else:
                    data = _exact(length + 2)
                    if data is None:
                        return None
                    args.append(data[:length])
            elif hdr.startswith(b"+") or hdr.startswith(b":"):
                args.append(hdr[1:])
            else:
                args.append(hdr)
        return args, b"".join(raw_parts)
