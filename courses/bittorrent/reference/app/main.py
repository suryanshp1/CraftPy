"""Reference solution for Build your own BitTorrent (all 19 stages)."""

from __future__ import annotations

import hashlib
import json
import math
import os
import socket
import struct
import sys
import urllib.parse
import urllib.request

BLOCK_SIZE = 16 * 1024  # 16 KiB
METADATA_PIECE_SIZE = 16 * 1024  # 16 KiB (BEP-9)
CLIENT_UT_METADATA_ID = 16
PSTR = b"BitTorrent protocol"
PEER_ID = b"-PC0001-" + b"0123456789ab"

# Peer wire message IDs
MSG_CHOKE = 0
MSG_UNCHOKE = 1
MSG_INTERESTED = 2
MSG_NOT_INTERESTED = 3
MSG_HAVE = 4
MSG_BITFIELD = 5
MSG_REQUEST = 6
MSG_PIECE = 7
MSG_CANCEL = 8
MSG_EXTENDED = 20

EXT_HANDSHAKE_ID = 0
EXT_FLAG_BYTE_INDEX = 5
EXT_FLAG_BIT = 0x10  # 20th bit from the right (BEP-10)


# --------------------------------------------------------------------------- #
# Bencode encoder & decoder
# --------------------------------------------------------------------------- #
def _bdecode_at(data: bytes, idx: int):
    if idx >= len(data):
        raise ValueError("Unexpected end of bencoded data")
    ch = data[idx : idx + 1]

    if ch == b"i":
        end = data.find(b"e", idx + 1)
        if end == -1:
            raise ValueError("Unterminated bencoded integer")
        num_bytes = data[idx + 1 : end]
        if not num_bytes:
            raise ValueError("Empty bencoded integer")
        if num_bytes == b"-0":
            raise ValueError("Negative zero is invalid in bencode")
        if num_bytes.startswith(b"0") and len(num_bytes) > 1:
            raise ValueError("Leading zero in bencoded integer")
        if num_bytes.startswith(b"-0"):
            raise ValueError("Leading zero in negative bencoded integer")
        return int(num_bytes), end + 1

    if ch == b"l":
        items = []
        pos = idx + 1
        while True:
            if pos >= len(data):
                raise ValueError("Unterminated bencoded list")
            if data[pos : pos + 1] == b"e":
                return items, pos + 1
            item, pos = _bdecode_at(data, pos)
            items.append(item)

    if ch == b"d":
        result = {}
        pos = idx + 1
        while True:
            if pos >= len(data):
                raise ValueError("Unterminated bencoded dictionary")
            if data[pos : pos + 1] == b"e":
                return result, pos + 1
            key, pos = _bdecode_at(data, pos)
            if not isinstance(key, bytes):
                raise ValueError("Bencoded dictionary keys must be byte strings")
            val, pos = _bdecode_at(data, pos)
            result[key] = val

    if ch.isdigit():
        colon = data.find(b":", idx)
        if colon == -1:
            raise ValueError("Missing ':' in bencoded string")
        length = int(data[idx:colon])
        start = colon + 1
        end = start + length
        if end > len(data):
            raise ValueError("Truncated bencoded string")
        return data[start:end], end

    raise ValueError(f"Invalid bencode prefix byte: {ch!r} at index {idx}")


def bdecode(data: bytes):
    val, end = _bdecode_at(data, 0)
    if end != len(data):
        raise ValueError(f"Trailing bytes after bencoded value at index {end}")
    return val


def bencode(value) -> bytes:
    if isinstance(value, bool):
        raise TypeError("Booleans are not valid bencode values")
    if isinstance(value, int):
        return f"i{value}e".encode("ascii")
    if isinstance(value, bytes):
        return f"{len(value)}:".encode("ascii") + value
    if isinstance(value, str):
        encoded = value.encode("utf-8")
        return f"{len(encoded)}:".encode("ascii") + encoded
    if isinstance(value, list):
        return b"l" + b"".join(bencode(x) for x in value) + b"e"
    if isinstance(value, dict):
        items = []
        for k, v in value.items():
            kb = k if isinstance(k, bytes) else k.encode("utf-8")
            items.append((kb, v))
        items.sort(key=lambda pair: pair[0])
        return b"d" + b"".join(bencode(k) + bencode(v) for k, v in items) + b"e"
    raise TypeError(f"Unsupported type for bencode: {type(value).__name__}")


def to_jsonable(value):
    if isinstance(value, bytes):
        return value.decode("utf-8")
    if isinstance(value, list):
        return [to_jsonable(x) for x in value]
    if isinstance(value, dict):
        return {
            (k.decode("utf-8") if isinstance(k, bytes) else str(k)): to_jsonable(v)
            for k, v in value.items()
        }
    return value


# --------------------------------------------------------------------------- #
# Torrent & magnet parsing
# --------------------------------------------------------------------------- #
def parse_torrent_file(path: str) -> dict:
    with open(path, "rb") as f:
        raw = f.read()
    meta = bdecode(raw)
    info = meta[b"info"]
    info_hash = hashlib.sha1(bencode(info)).digest()
    pieces_raw = info[b"pieces"]
    if len(pieces_raw) % 20 != 0:
        raise ValueError("Invalid pieces field length")
    piece_hashes = [pieces_raw[i : i + 20] for i in range(0, len(pieces_raw), 20)]
    return {
        "announce": meta[b"announce"].decode("utf-8"),
        "info": info,
        "info_hash": info_hash,
        "length": int(info[b"length"]),
        "piece_length": int(info[b"piece length"]),
        "piece_hashes": piece_hashes,
    }


def parse_magnet_link(link: str) -> dict:
    parsed = urllib.parse.urlparse(link)
    if parsed.scheme != "magnet":
        raise ValueError(f"Expected magnet: URL, got scheme {parsed.scheme!r}")
    params = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
    xts = params.get("xt", [])
    info_hash_hex = None
    for xt in xts:
        if xt.lower().startswith("urn:btih:"):
            info_hash_hex = xt[len("urn:btih:") :].lower()
            break
    if not info_hash_hex or len(info_hash_hex) != 40:
        raise ValueError(f"Missing or invalid info hash in magnet link: {link!r}")
    tracker_url = params.get("tr", [None])[0]
    name = params.get("dn", [None])[0]
    return {
        "info_hash_hex": info_hash_hex,
        "info_hash": bytes.fromhex(info_hash_hex),
        "tracker_url": tracker_url,
        "name": name,
    }


def print_torrent_info(tracker_url: str, length: int, info_hash_hex: str, piece_length: int, piece_hashes: list[bytes]) -> None:
    print(f"Tracker URL: {tracker_url}")
    print(f"Length: {length}")
    print(f"Info Hash: {info_hash_hex}")
    print(f"Piece Length: {piece_length}")
    print("Piece Hashes:")
    for h in piece_hashes:
        print(h.hex())


# --------------------------------------------------------------------------- #
# Tracker discovery
# --------------------------------------------------------------------------- #
def discover_peers(tracker_url: str, info_hash: bytes, left: int) -> list[tuple[str, int]]:
    query = urllib.parse.urlencode(
        {
            "info_hash": info_hash,
            "peer_id": PEER_ID,
            "port": 6881,
            "uploaded": 0,
            "downloaded": 0,
            "left": left,
            "compact": 1,
        },
        quote_via=urllib.parse.quote,
    )
    sep = "&" if "?" in tracker_url else "?"
    url = f"{tracker_url}{sep}{query}"
    with urllib.request.urlopen(url, timeout=10) as resp:
        body = resp.read()
    data = bdecode(body)
    if b"failure reason" in data:
        raise RuntimeError(f"Tracker error: {data[b'failure reason'].decode('utf-8', errors='replace')}")
    peers_raw = data[b"peers"]
    if len(peers_raw) % 6 != 0:
        raise ValueError("Compact peer list length must be a multiple of 6 bytes")
    peers = []
    for i in range(0, len(peers_raw), 6):
        ip = socket.inet_ntoa(peers_raw[i : i + 4])
        port = struct.unpack(">H", peers_raw[i + 4 : i + 6])[0]
        peers.append((ip, port))
    return peers


# --------------------------------------------------------------------------- #
# Peer wire protocol helpers
# --------------------------------------------------------------------------- #
def recv_exact(sock: socket.socket, n: int) -> bytes:
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError(f"Peer closed connection after {len(buf)}/{n} bytes")
        buf.extend(chunk)
    return bytes(buf)


def send_message(sock: socket.socket, msg_id: int, payload: bytes = b"") -> None:
    frame = struct.pack(">IB", 1 + len(payload), msg_id) + payload
    sock.sendall(frame)


def recv_message(sock: socket.socket) -> tuple[int, bytes]:
    while True:
        length = struct.unpack(">I", recv_exact(sock, 4))[0]
        if length == 0:
            # Keep-alive message
            continue
        body = recv_exact(sock, length)
        return body[0], body[1:]


def perform_handshake(sock: socket.socket, info_hash: bytes, supports_extensions: bool = False) -> tuple[bytes, bytes]:
    reserved = bytearray(8)
    if supports_extensions:
        reserved[EXT_FLAG_BYTE_INDEX] |= EXT_FLAG_BIT
    handshake = bytes([len(PSTR)]) + PSTR + bytes(reserved) + info_hash + PEER_ID
    sock.sendall(handshake)

    resp = recv_exact(sock, 68)
    if resp[0] != len(PSTR) or resp[1:20] != PSTR:
        raise ValueError(f"Invalid protocol header in handshake: {resp[:20]!r}")
    peer_reserved = resp[20:28]
    peer_info_hash = resp[28:48]
    if peer_info_hash != info_hash:
        raise ValueError("Peer responded with a different info hash")
    peer_id = resp[48:68]
    return peer_id, peer_reserved


def peer_supports_extensions(reserved: bytes) -> bool:
    return bool(reserved[EXT_FLAG_BYTE_INDEX] & EXT_FLAG_BIT)


def send_extension_handshake(sock: socket.socket) -> None:
    payload = bytes([EXT_HANDSHAKE_ID]) + bencode({b"m": {b"ut_metadata": CLIENT_UT_METADATA_ID}})
    send_message(sock, MSG_EXTENDED, payload)


def recv_extension_handshake(sock: socket.socket) -> dict:
    while True:
        msg_id, payload = recv_message(sock)
        if msg_id == MSG_EXTENDED and payload and payload[0] == EXT_HANDSHAKE_ID:
            return bdecode(payload[1:])
        # Ignore bitfield / have / choke / etc. while waiting for ext handshake.


def fetch_metadata(sock: socket.socket, peer_ut_metadata_id: int, expected_info_hash: bytes, metadata_size: int | None) -> dict:
    def request_piece(piece_idx: int) -> tuple[dict, bytes]:
        req = bencode({b"msg_type": 0, b"piece": piece_idx})
        send_message(sock, MSG_EXTENDED, bytes([peer_ut_metadata_id]) + req)
        while True:
            msg_id, payload = recv_message(sock)
            if msg_id == MSG_EXTENDED and payload and payload[0] == CLIENT_UT_METADATA_ID:
                header, end = _bdecode_at(payload[1:], 0)
                if header.get(b"msg_type") == 2:
                    raise RuntimeError("Peer rejected metadata request")
                if header.get(b"msg_type") == 1 and header.get(b"piece") == piece_idx:
                    return header, payload[1 + end :]

    first_header, first_chunk = request_piece(0)
    total_size = int(first_header.get(b"total_size", metadata_size or len(first_chunk)))
    num_pieces = max(1, math.ceil(total_size / METADATA_PIECE_SIZE))
    chunks = [first_chunk]
    for idx in range(1, num_pieces):
        _, chunk = request_piece(idx)
        chunks.append(chunk)

    raw_info = b"".join(chunks)
    if len(raw_info) != total_size:
        raise ValueError(f"Expected {total_size} metadata bytes, got {len(raw_info)}")
    actual_hash = hashlib.sha1(raw_info).digest()
    if actual_hash != expected_info_hash:
        raise ValueError(
            f"Metadata info hash mismatch: expected {expected_info_hash.hex()}, got {actual_hash.hex()}"
        )
    info = bdecode(raw_info)
    pieces_raw = info[b"pieces"]
    piece_hashes = [pieces_raw[i : i + 20] for i in range(0, len(pieces_raw), 20)]
    return {
        "info": info,
        "info_hash": expected_info_hash,
        "length": int(info[b"length"]),
        "piece_length": int(info[b"piece length"]),
        "piece_hashes": piece_hashes,
    }


def download_piece_from_sock(
    sock: socket.socket,
    piece_index: int,
    total_length: int,
    piece_length: int,
    expected_hash: bytes,
    already_unchoked: bool = False,
) -> tuple[bytes, bool]:
    unchoked = already_unchoked
    if not unchoked:
        send_message(sock, MSG_INTERESTED)
        while not unchoked:
            msg_id, _ = recv_message(sock)
            if msg_id == MSG_UNCHOKE:
                unchoked = True

    piece_start = piece_index * piece_length
    this_piece_len = min(piece_length, total_length - piece_start)
    if this_piece_len <= 0:
        raise ValueError(f"Piece index {piece_index} is out of range")

    blocks: list[tuple[int, int]] = []
    offset = 0
    while offset < this_piece_len:
        length = min(BLOCK_SIZE, this_piece_len - offset)
        blocks.append((offset, length))
        offset += length

    piece_buf = bytearray(this_piece_len)
    received: set[int] = set()
    next_to_send = 0
    max_in_flight = 5

    while len(received) < len(blocks):
        while next_to_send < len(blocks) and (next_to_send - len(received)) < max_in_flight:
            begin, length = blocks[next_to_send]
            payload = struct.pack(">III", piece_index, begin, length)
            send_message(sock, MSG_REQUEST, payload)
            next_to_send += 1

        msg_id, payload = recv_message(sock)
        if msg_id == MSG_PIECE:
            recv_index, recv_begin = struct.unpack(">II", payload[:8])
            block_data = payload[8:]
            if recv_index == piece_index:
                piece_buf[recv_begin : recv_begin + len(block_data)] = block_data
                received.add(recv_begin)
        elif msg_id == MSG_CHOKE:
            unchoked = False
            send_message(sock, MSG_INTERESTED)
            while not unchoked:
                mid, _ = recv_message(sock)
                if mid == MSG_UNCHOKE:
                    unchoked = True

    data = bytes(piece_buf)
    digest = hashlib.sha1(data).digest()
    if digest != expected_hash:
        raise ValueError(
            f"Piece {piece_index} hash mismatch: expected {expected_hash.hex()}, got {digest.hex()}"
        )
    return data, unchoked


def _parse_output_args(args: list[str]) -> tuple[str, list[str]]:
    if "-o" in args:
        i = args.index("-o")
        out_path = args[i + 1]
        rest = args[:i] + args[i + 2 :]
        return out_path, rest
    raise ValueError("Missing -o <output_path> flag")


def _write_bytes(path: str, data: bytes) -> None:
    parent = os.path.dirname(os.path.abspath(path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


def _connect_and_magnet_handshake(magnet: dict) -> tuple[socket.socket, bytes, int, int | None]:
    if not magnet["tracker_url"]:
        raise ValueError("Magnet link is missing a tracker URL (tr=)")
    peers = discover_peers(magnet["tracker_url"], magnet["info_hash"], left=999)
    if not peers:
        raise RuntimeError("Tracker returned no peers")
    host, port = peers[0]
    sock = socket.create_connection((host, port), timeout=10)
    sock.settimeout(10)
    peer_id, reserved = perform_handshake(sock, magnet["info_hash"], supports_extensions=True)
    if not peer_supports_extensions(reserved):
        sock.close()
        raise RuntimeError("Peer does not support BEP-10 extensions")
    send_extension_handshake(sock)
    ext_hs = recv_extension_handshake(sock)
    ut_metadata_id = int(ext_hs[b"m"][b"ut_metadata"])
    metadata_size = int(ext_hs[b"metadata_size"]) if b"metadata_size" in ext_hs else None
    return sock, peer_id, ut_metadata_id, metadata_size


# --------------------------------------------------------------------------- #
# CLI entry point
# --------------------------------------------------------------------------- #
def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python -m app.main <command> ...")
    command = sys.argv[1]
    args = sys.argv[2:]

    if command == "decode":
        decoded = bdecode(args[0].encode("latin-1"))
        print(json.dumps(to_jsonable(decoded)))

    elif command == "info":
        t = parse_torrent_file(args[0])
        print_torrent_info(
            t["announce"],
            t["length"],
            t["info_hash"].hex(),
            t["piece_length"],
            t["piece_hashes"],
        )

    elif command == "peers":
        t = parse_torrent_file(args[0])
        for ip, port in discover_peers(t["announce"], t["info_hash"], t["length"]):
            print(f"{ip}:{port}")

    elif command == "handshake":
        t = parse_torrent_file(args[0])
        host, port_s = args[1].rsplit(":", 1)
        with socket.create_connection((host, int(port_s)), timeout=10) as sock:
            sock.settimeout(10)
            peer_id, _ = perform_handshake(sock, t["info_hash"])
            print(f"Peer ID: {peer_id.hex()}")

    elif command == "download_piece":
        out_path, rest = _parse_output_args(args)
        torrent_path, piece_index = rest[0], int(rest[1])
        t = parse_torrent_file(torrent_path)
        peers = discover_peers(t["announce"], t["info_hash"], t["length"])
        if not peers:
            raise RuntimeError("Tracker returned no peers")
        host, port = peers[0]
        with socket.create_connection((host, port), timeout=10) as sock:
            sock.settimeout(10)
            perform_handshake(sock, t["info_hash"])
            data, _ = download_piece_from_sock(
                sock,
                piece_index,
                t["length"],
                t["piece_length"],
                t["piece_hashes"][piece_index],
            )
        _write_bytes(out_path, data)

    elif command == "download":
        out_path, rest = _parse_output_args(args)
        t = parse_torrent_file(rest[0])
        peers = discover_peers(t["announce"], t["info_hash"], t["length"])
        if not peers:
            raise RuntimeError("Tracker returned no peers")
        host, port = peers[0]
        chunks = []
        with socket.create_connection((host, port), timeout=10) as sock:
            sock.settimeout(10)
            perform_handshake(sock, t["info_hash"])
            unchoked = False
            for idx, expected_hash in enumerate(t["piece_hashes"]):
                data, unchoked = download_piece_from_sock(
                    sock,
                    idx,
                    t["length"],
                    t["piece_length"],
                    expected_hash,
                    already_unchoked=unchoked,
                )
                chunks.append(data)
        _write_bytes(out_path, b"".join(chunks))

    elif command == "magnet_parse":
        m = parse_magnet_link(args[0])
        if m["tracker_url"] is not None:
            print(f"Tracker URL: {m['tracker_url']}")
        print(f"Info Hash: {m['info_hash_hex']}")

    elif command == "magnet_handshake":
        m = parse_magnet_link(args[0])
        sock, peer_id, ut_metadata_id, _ = _connect_and_magnet_handshake(m)
        with sock:
            print(f"Peer ID: {peer_id.hex()}")
            print(f"Peer Metadata Extension ID: {ut_metadata_id}")

    elif command == "magnet_info":
        m = parse_magnet_link(args[0])
        sock, _, ut_metadata_id, metadata_size = _connect_and_magnet_handshake(m)
        with sock:
            meta = fetch_metadata(sock, ut_metadata_id, m["info_hash"], metadata_size)
        print_torrent_info(
            m["tracker_url"] or "",
            meta["length"],
            m["info_hash_hex"],
            meta["piece_length"],
            meta["piece_hashes"],
        )

    elif command == "magnet_download_piece":
        out_path, rest = _parse_output_args(args)
        magnet_link, piece_index = rest[0], int(rest[1])
        m = parse_magnet_link(magnet_link)
        sock, _, ut_metadata_id, metadata_size = _connect_and_magnet_handshake(m)
        with sock:
            meta = fetch_metadata(sock, ut_metadata_id, m["info_hash"], metadata_size)
            data, _ = download_piece_from_sock(
                sock,
                piece_index,
                meta["length"],
                meta["piece_length"],
                meta["piece_hashes"][piece_index],
            )
        _write_bytes(out_path, data)

    elif command == "magnet_download":
        out_path, rest = _parse_output_args(args)
        m = parse_magnet_link(rest[0])
        sock, _, ut_metadata_id, metadata_size = _connect_and_magnet_handshake(m)
        chunks = []
        with sock:
            meta = fetch_metadata(sock, ut_metadata_id, m["info_hash"], metadata_size)
            unchoked = False
            for idx, expected_hash in enumerate(meta["piece_hashes"]):
                data, unchoked = download_piece_from_sock(
                    sock,
                    idx,
                    meta["length"],
                    meta["piece_length"],
                    expected_hash,
                    already_unchoked=unchoked,
                )
                chunks.append(data)
        _write_bytes(out_path, b"".join(chunks))

    else:
        raise SystemExit(f"Unknown command: {command}")


if __name__ == "__main__":
    main()
