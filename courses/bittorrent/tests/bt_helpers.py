"""Shared offline helpers, bencode codec, mock HTTP tracker, and mock BitTorrent peer."""

from __future__ import annotations

import hashlib
import http.server
import math
import socket
import struct
import threading
import time
import urllib.parse
from typing import Callable, Optional

from harness import fail

BLOCK_SIZE = 16 * 1024
METADATA_PIECE_SIZE = 16 * 1024
PSTR = b"BitTorrent protocol"
MSG_CHOKE = 0
MSG_UNCHOKE = 1
MSG_INTERESTED = 2
MSG_BITFIELD = 5
MSG_REQUEST = 6
MSG_PIECE = 7
MSG_EXTENDED = 20
EXT_FLAG_BYTE_INDEX = 5
EXT_FLAG_BIT = 0x10


# --------------------------------------------------------------------------- #
# Bencode helpers
# --------------------------------------------------------------------------- #
def bencode(value) -> bytes:
    if isinstance(value, bool):
        raise TypeError("bool is not valid bencode")
    if isinstance(value, int):
        return f"i{value}e".encode("ascii")
    if isinstance(value, bytes):
        return f"{len(value)}:".encode("ascii") + value
    if isinstance(value, str):
        raw = value.encode("utf-8")
        return f"{len(raw)}:".encode("ascii") + raw
    if isinstance(value, list):
        return b"l" + b"".join(bencode(x) for x in value) + b"e"
    if isinstance(value, dict):
        items = sorted(
            ((k if isinstance(k, bytes) else k.encode("utf-8"), v) for k, v in value.items()),
            key=lambda kv: kv[0],
        )
        return b"d" + b"".join(bencode(k) + bencode(v) for k, v in items) + b"e"
    raise TypeError(f"Unsupported type: {type(value).__name__}")


def bdecode_at(data: bytes, idx: int = 0):
    ch = data[idx : idx + 1]
    if ch == b"i":
        end = data.index(b"e", idx + 1)
        return int(data[idx + 1 : end]), end + 1
    if ch == b"l":
        items = []
        pos = idx + 1
        while data[pos : pos + 1] != b"e":
            val, pos = bdecode_at(data, pos)
            items.append(val)
        return items, pos + 1
    if ch == b"d":
        out = {}
        pos = idx + 1
        while data[pos : pos + 1] != b"e":
            k, pos = bdecode_at(data, pos)
            v, pos = bdecode_at(data, pos)
            out[k] = v
        return out, pos + 1
    if ch.isdigit():
        colon = data.index(b":", idx)
        n = int(data[idx:colon])
        start = colon + 1
        return data[start : start + n], start + n
    raise ValueError(f"Invalid bencode at {idx}: {data[idx:idx+16]!r}")


def bdecode(data: bytes):
    val, end = bdecode_at(data, 0)
    if end != len(data):
        raise ValueError(f"Trailing bytes at {end}")
    return val


# --------------------------------------------------------------------------- #
# Torrent & magnet builders
# --------------------------------------------------------------------------- #
def deterministic_bytes(size: int, seed: int = 17) -> bytes:
    """Generate deterministic pseudo-random bytes so piece hashes are distinct."""
    out = bytearray()
    counter = 0
    while len(out) < size:
        block = hashlib.sha256(f"{seed}:{counter}".encode("ascii")).digest()
        out.extend(block)
        counter += 1
    return bytes(out[:size])


def make_torrent(
    file_data: bytes,
    tracker_url: str,
    piece_length: int = 32768,
    name: str = "sample.bin",
) -> dict:
    piece_hashes = [
        hashlib.sha1(file_data[i : i + piece_length]).digest()
        for i in range(0, len(file_data), piece_length)
    ]
    info_dict = {
        b"length": len(file_data),
        b"name": name.encode("utf-8"),
        b"piece length": piece_length,
        b"pieces": b"".join(piece_hashes),
    }
    raw_info = bencode(info_dict)
    info_hash = hashlib.sha1(raw_info).digest()
    torrent_dict = {
        b"announce": tracker_url.encode("utf-8"),
        b"info": info_dict,
    }
    return {
        "torrent_bytes": bencode(torrent_dict),
        "info_dict": info_dict,
        "raw_info": raw_info,
        "info_hash": info_hash,
        "info_hash_hex": info_hash.hex(),
        "piece_length": piece_length,
        "piece_hashes": piece_hashes,
        "piece_hashes_hex": [h.hex() for h in piece_hashes],
        "length": len(file_data),
        "name": name,
        "file_data": file_data,
        "tracker_url": tracker_url,
    }


def make_magnet(info_hash_hex: str, tracker_url: Optional[str] = None, name: Optional[str] = None) -> str:
    parts = [f"xt=urn:btih:{info_hash_hex}"]
    if name is not None:
        parts.append(f"dn={urllib.parse.quote(name, safe='')}")
    if tracker_url is not None:
        parts.append(f"tr={urllib.parse.quote(tracker_url, safe='')}")
    return "magnet:?" + "&".join(parts)


def parse_kv_output(stdout: str, logs: Optional[str] = None) -> dict[str, str]:
    """Parse 'Key: Value' lines from CLI stdout."""
    out: dict[str, str] = {}
    for line in stdout.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip().lower()] = v.strip()
    return out


def parse_piece_hashes(stdout: str) -> list[str]:
    lines = stdout.splitlines()
    for i, line in enumerate(lines):
        if line.strip().lower().startswith("piece hashes:"):
            hashes = []
            for hline in lines[i + 1 :]:
                s = hline.strip()
                if not s:
                    break
                hashes.append(s)
            return hashes
    return []


# --------------------------------------------------------------------------- #
# Mock HTTP Tracker (offline, ephemeral port)
# --------------------------------------------------------------------------- #
class MockTracker:
    """Minimal BEP-3 / BEP-23 HTTP tracker serving compact peer lists."""

    def __init__(self, peers: list[tuple[str, int]], interval: int = 60):
        self.peers = list(peers)
        self.interval = interval
        self.requests: list[dict] = []
        self._lock = threading.Lock()
        self._httpd: Optional[http.server.ThreadingHTTPServer] = None
        self._thread: Optional[threading.Thread] = None
        self.port: int = 0

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.port}/announce"

    def compact_peers(self) -> bytes:
        return b"".join(socket.inet_aton(ip) + struct.pack(">H", port) for ip, port in self.peers)

    def _make_handler(self):
        tracker = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, format, *args):  # noqa: A002
                pass

            def do_GET(self):
                parsed = urllib.parse.urlsplit(self.path)
                if parsed.path != "/announce":
                    self.send_response(404)
                    self.end_headers()
                    return

                raw_params: dict[str, str] = {}
                raw_bytes_params: dict[str, bytes] = {}
                for part in parsed.query.split("&"):
                    if not part:
                        continue
                    k, _, v = part.partition("=")
                    key = urllib.parse.unquote_plus(k)
                    raw_params[key] = urllib.parse.unquote(v)
                    raw_bytes_params[key] = urllib.parse.unquote_to_bytes(v.replace("+", " "))

                with tracker._lock:
                    tracker.requests.append(
                        {
                            "path": parsed.path,
                            "query": parsed.query,
                            "params": raw_params,
                            "raw_params": raw_bytes_params,
                        }
                    )

                body = bencode({b"interval": tracker.interval, b"peers": tracker.compact_peers()})
                self.send_response(200)
                self.send_header("Content-Type", "text/plain")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        return Handler

    def __enter__(self) -> "MockTracker":
        self._httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), self._make_handler())
        self._httpd.daemon_threads = True
        self.port = self._httpd.server_address[1]
        self._thread = threading.Thread(target=self._httpd.serve_forever, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, *exc) -> None:
        if self._httpd is not None:
            self._httpd.shutdown()
            self._httpd.server_close()
        if self._thread is not None:
            self._thread.join(timeout=2)


# --------------------------------------------------------------------------- #
# Mock BitTorrent Peer (TCP + BEP-3 + BEP-10 + BEP-9, offline)
# --------------------------------------------------------------------------- #
def _recv_exact(sock: socket.socket, n: int) -> bytes:
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("EOF")
        buf.extend(chunk)
    return bytes(buf)


def _send_msg(sock: socket.socket, msg_id: int, payload: bytes = b"") -> None:
    sock.sendall(struct.pack(">IB", 1 + len(payload), msg_id) + payload)


def _recv_msg(sock: socket.socket) -> tuple[int, bytes]:
    while True:
        length = struct.unpack(">I", _recv_exact(sock, 4))[0]
        if length == 0:
            continue
        body = _recv_exact(sock, length)
        return body[0], body[1:]


class MockPeer:
    """Offline mock BitTorrent peer speaking BEP-3, BEP-10, and BEP-9."""

    def __init__(
        self,
        info_hash: bytes,
        peer_id: bytes = b"-MK0001-abcdef123456",
        file_data: bytes = b"",
        piece_length: int = 32768,
        raw_info_bytes: bytes = b"",
        support_extensions: bool = True,
        ut_metadata_id: int = 16,
        send_bitfield: bool = True,
        send_ext_handshake_on_connect: bool = True,
    ):
        assert len(info_hash) == 20
        assert len(peer_id) == 20
        self.info_hash = info_hash
        self.peer_id = peer_id
        self.file_data = file_data
        self.piece_length = piece_length
        self.raw_info_bytes = raw_info_bytes
        self.support_extensions = support_extensions
        self.ut_metadata_id = ut_metadata_id
        self.send_bitfield = send_bitfield
        self.send_ext_handshake_on_connect = send_ext_handshake_on_connect

        self._cond = threading.Condition()
        self.handshakes: list[dict] = []
        self.ext_handshakes: list[dict] = []
        self.metadata_requests: list[dict] = []
        self.piece_requests: list[tuple[int, int, int]] = []
        self.interested_count = 0

        self._stop = threading.Event()
        self._sock: Optional[socket.socket] = None
        self._thread: Optional[threading.Thread] = None
        self.host = "127.0.0.1"
        self.port = 0

    @property
    def addr(self) -> str:
        return f"{self.host}:{self.port}"

    def wait_for(self, predicate: Callable[[], bool], timeout: float = 2.0) -> bool:
        deadline = time.time() + timeout
        with self._cond:
            while not predicate():
                remaining = deadline - time.time()
                if remaining <= 0:
                    return False
                self._cond.wait(timeout=remaining)
            return True

    def _bitfield_bytes(self) -> bytes:
        if not self.file_data:
            return b""
        num_pieces = math.ceil(len(self.file_data) / self.piece_length)
        num_bytes = math.ceil(num_pieces / 8)
        bf = bytearray(num_bytes)
        for i in range(num_pieces):
            bf[i // 8] |= 1 << (7 - (i % 8))
        return bytes(bf)

    def _build_ext_handshake_payload(self) -> bytes:
        d: dict = {b"m": {b"ut_metadata": self.ut_metadata_id}}
        if self.raw_info_bytes:
            d[b"metadata_size"] = len(self.raw_info_bytes)
        return bytes([0]) + bencode(d)

    def _handle_client(self, conn: socket.socket) -> None:
        conn.settimeout(5.0)
        client_ut_metadata_id = 1
        sent_ext_hs = False
        try:
            hs = _recv_exact(conn, 68)
            pstrlen = hs[0]
            pstr = hs[1:20]
            reserved = hs[20:28]
            info_hash = hs[28:48]
            client_peer_id = hs[48:68]
            with self._cond:
                self.handshakes.append(
                    {
                        "pstrlen": pstrlen,
                        "pstr": pstr,
                        "reserved": reserved,
                        "info_hash": info_hash,
                        "peer_id": client_peer_id,
                    }
                )
                self._cond.notify_all()

            peer_reserved = bytearray(8)
            if self.support_extensions:
                peer_reserved[EXT_FLAG_BYTE_INDEX] |= EXT_FLAG_BIT
            resp_hs = bytes([len(PSTR)]) + PSTR + bytes(peer_reserved) + self.info_hash + self.peer_id
            conn.sendall(resp_hs)

            if self.send_bitfield:
                bf = self._bitfield_bytes()
                if bf:
                    _send_msg(conn, MSG_BITFIELD, bf)

            client_supports_ext = bool(reserved[EXT_FLAG_BYTE_INDEX] & EXT_FLAG_BIT)
            if self.support_extensions and client_supports_ext and self.send_ext_handshake_on_connect:
                _send_msg(conn, MSG_EXTENDED, self._build_ext_handshake_payload())
                sent_ext_hs = True

            while not self._stop.is_set():
                msg_id, payload = _recv_msg(conn)
                if msg_id == MSG_INTERESTED:
                    with self._cond:
                        self.interested_count += 1
                        self._cond.notify_all()
                    _send_msg(conn, MSG_UNCHOKE)
                elif msg_id == MSG_REQUEST and len(payload) == 12:
                    index, begin, length = struct.unpack(">III", payload)
                    with self._cond:
                        self.piece_requests.append((index, begin, length))
                        self._cond.notify_all()
                    start = index * self.piece_length + begin
                    block = self.file_data[start : start + length]
                    _send_msg(conn, MSG_PIECE, struct.pack(">II", index, begin) + block)
                elif msg_id == MSG_EXTENDED and payload:
                    ext_id = payload[0]
                    if ext_id == 0:
                        ext_dict = bdecode(payload[1:])
                        m_dict = ext_dict.get(b"m", {})
                        if isinstance(m_dict, dict) and b"ut_metadata" in m_dict:
                            client_ut_metadata_id = int(m_dict[b"ut_metadata"])
                        with self._cond:
                            self.ext_handshakes.append(ext_dict)
                            self._cond.notify_all()
                        if self.support_extensions and not sent_ext_hs:
                            _send_msg(conn, MSG_EXTENDED, self._build_ext_handshake_payload())
                            sent_ext_hs = True
                    elif ext_id == self.ut_metadata_id:
                        req_dict = bdecode(payload[1:])
                        with self._cond:
                            self.metadata_requests.append({"ext_id": ext_id, "dict": req_dict})
                            self._cond.notify_all()
                        if req_dict.get(b"msg_type") == 0 and self.raw_info_bytes:
                            piece_idx = int(req_dict.get(b"piece", 0))
                            start = piece_idx * METADATA_PIECE_SIZE
                            chunk = self.raw_info_bytes[start : start + METADATA_PIECE_SIZE]
                            hdr = bencode(
                                {
                                    b"msg_type": 1,
                                    b"piece": piece_idx,
                                    b"total_size": len(self.raw_info_bytes),
                                }
                            )
                            _send_msg(conn, MSG_EXTENDED, bytes([client_ut_metadata_id]) + hdr + chunk)
        except (OSError, ConnectionError, ValueError):
            pass
        finally:
            try:
                conn.close()
            except OSError:
                pass

    def _accept_loop(self) -> None:
        assert self._sock is not None
        while not self._stop.is_set():
            try:
                conn, _ = self._sock.accept()
            except OSError:
                break
            t = threading.Thread(target=self._handle_client, args=(conn,), daemon=True)
            t.start()

    def __enter__(self) -> "MockPeer":
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((self.host, 0))
        s.listen(16)
        s.settimeout(0.25)
        self._sock = s
        self.port = s.getsockname()[1]
        self._thread = threading.Thread(target=self._accept_loop, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, *exc) -> None:
        self._stop.set()
        if self._sock is not None:
            try:
                self._sock.close()
            except OSError:
                pass
        if self._thread is not None:
            self._thread.join(timeout=2)


def assert_json_output(res, expected, what: str = "decoded value"):
    import json

    if res.returncode != 0:
        fail(f"Expected exit code 0, got {res.returncode}.", res.logs)
    raw = res.stdout.strip()
    if not raw:
        fail(f"Expected JSON output for {what}, but stdout was empty.", res.logs)
    try:
        actual = json.loads(raw)
    except json.JSONDecodeError as exc:
        fail(f"Stdout is not valid JSON ({exc}): {raw!r}", res.logs)
        raise
    if actual != expected:
        fail(f"Unexpected {what}.\n  expected: {expected!r}\n  received: {actual!r}", res.logs)
