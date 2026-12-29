"""Minimal RDB binary format parser and empty RDB payload for replication."""

from __future__ import annotations

import os
import struct
import time

# Canonical empty Redis RDB (version 0011) used in PSYNC FULLRESYNC transfers.
EMPTY_RDB_BYTES = bytes.fromhex(
    "524544495330303131fa0972656469732d76657205372e322e30fa0a72656469732d62697473c040"
    "fa056374696d65c26d08bc65fa08757365642d6d656dc2b0c41000fa08616f662d62617365c000ff"
    "f06e3bfec0ff5aa2"
)


def _read_byte(data: bytes, pos: int) -> tuple[int, int]:
    return data[pos], pos + 1


def _read_length(data: bytes, pos: int) -> tuple[int, bool, int]:
    """Return (value, is_encoded, new_pos)."""
    b = data[pos]
    pos += 1
    enc_type = (b & 0xC0) >> 6
    if enc_type == 0:
        return b & 0x3F, False, pos
    if enc_type == 1:
        val = ((b & 0x3F) << 8) | data[pos]
        return val, False, pos + 1
    if enc_type == 2:
        if b == 0x80:
            val = struct.unpack_from(">I", data, pos)[0]
            return val, False, pos + 4
        if b == 0x81:
            val = struct.unpack_from(">Q", data, pos)[0]
            return val, False, pos + 8
        val = struct.unpack_from(">I", data, pos)[0]
        return val, False, pos + 4
    # enc_type == 3: special encoding
    return b & 0x3F, True, pos


def _lzf_decompress(src: bytes, out_len: int) -> bytes:
    """Decompress Redis LZF-compressed payload."""
    out = bytearray()
    i = 0
    n = len(src)
    while i < n:
        ctrl = src[i]
        i += 1
        if ctrl < 32:
            length = ctrl + 1
            out.extend(src[i : i + length])
            i += length
        else:
            length = ctrl >> 5
            ref = len(out) - ((ctrl & 0x1F) << 8) - 1
            if length == 7:
                length += src[i]
                i += 1
            ref -= src[i]
            i += 1
            length += 2
            for _ in range(length):
                out.append(out[ref])
                ref += 1
    return bytes(out[:out_len])


def _read_string(data: bytes, pos: int) -> tuple[bytes, int]:
    val, is_encoded, pos = _read_length(data, pos)
    if not is_encoded:
        return data[pos : pos + val], pos + val
    if val == 0:
        num = struct.unpack_from("<b", data, pos)[0]
        return str(num).encode("ascii"), pos + 1
    if val == 1:
        num = struct.unpack_from("<h", data, pos)[0]
        return str(num).encode("ascii"), pos + 2
    if val == 2:
        num = struct.unpack_from("<i", data, pos)[0]
        return str(num).encode("ascii"), pos + 4
    if val == 3:
        clen, _, pos = _read_length(data, pos)
        ulen, _, pos = _read_length(data, pos)
        raw = _lzf_decompress(data[pos : pos + clen], ulen)
        return raw, pos + clen
    raise ValueError(f"Unsupported RDB string encoding: {val}")


def load_rdb(directory: str, filename: str) -> dict[str, tuple[bytes, float | None]]:
    """Load string keys (and optional expiry timestamp in ms) from an RDB file."""
    path = os.path.join(directory, filename)
    if not os.path.isfile(path):
        return {}
    with open(path, "rb") as f:
        data = f.read()
    if len(data) < 9 or not data.startswith(b"REDIS"):
        return {}
    pos = 9  # skip "REDIS" + 4-byte version
    entries: dict[str, tuple[bytes, float | None]] = {}
    expiry_ms: float | None = None
    now_ms = time.time() * 1000.0

    while pos < len(data):
        opcode, pos = _read_byte(data, pos)
        if opcode == 0xFF:  # EOF
            break
        if opcode == 0xFA:  # AUX metadata
            _, pos = _read_string(data, pos)
            _, pos = _read_string(data, pos)
            continue
        if opcode == 0xFE:  # DB selector
            _, _, pos = _read_length(data, pos)
            continue
        if opcode == 0xFB:  # Resize DB hash tables
            _, _, pos = _read_length(data, pos)
            _, _, pos = _read_length(data, pos)
            continue
        if opcode == 0xFC:  # Expire time in milliseconds (uint64 LE)
            ts = struct.unpack_from("<Q", data, pos)[0]
            pos += 8
            expiry_ms = float(ts)
            continue
        if opcode == 0xFD:  # Expire time in seconds (uint32 LE)
            ts = struct.unpack_from("<I", data, pos)[0]
            pos += 4
            expiry_ms = float(ts) * 1000.0
            continue
        # Otherwise opcode is the value type
        value_type = opcode
        key_bytes, pos = _read_string(data, pos)
        if value_type == 0:
            val_bytes, pos = _read_string(data, pos)
            if expiry_ms is None or expiry_ms > now_ms:
                key = key_bytes.decode("utf-8", errors="replace")
                entries[key] = (val_bytes, expiry_ms)
        expiry_ms = None
    return entries
