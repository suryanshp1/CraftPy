"""Pure-Python Git helpers and offline Smart HTTP v1 server for stage tests."""

from __future__ import annotations

import hashlib
import http.server
import struct
import threading
import zlib
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator
from urllib.parse import parse_qs, urlparse

OBJ_COMMIT = 1
OBJ_TREE = 2
OBJ_BLOB = 3
OBJ_TAG = 4
OBJ_OFS_DELTA = 6
OBJ_REF_DELTA = 7

TYPE_TO_ID = {
    "commit": OBJ_COMMIT,
    "tree": OBJ_TREE,
    "blob": OBJ_BLOB,
    "tag": OBJ_TAG,
}


def hash_object_bytes(obj_type: str, content: bytes) -> tuple[str, bytes]:
    """Return ``(hex_sha1, raw_uncompressed_store_bytes)`` for a Git object."""
    store = f"{obj_type} {len(content)}\0".encode("ascii") + content
    return hashlib.sha1(store).hexdigest(), store


def init_repo(root: Path, branch: str = "main") -> Path:
    """Create a minimal valid ``.git`` directory inside ``root``."""
    git_dir = root / ".git"
    (git_dir / "objects").mkdir(parents=True, exist_ok=True)
    (git_dir / "refs" / "heads").mkdir(parents=True, exist_ok=True)
    (git_dir / "HEAD").write_text(f"ref: refs/heads/{branch}\n", encoding="ascii")
    return git_dir


def write_object(git_dir: Path, obj_type: str, content: bytes) -> str:
    """Write a loose zlib-compressed Git object into ``git_dir/objects`` and return its SHA-1."""
    sha, store = hash_object_bytes(obj_type, content)
    path = git_dir / "objects" / sha[:2] / sha[2:]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(zlib.compress(store))
    return sha


def read_object(git_dir: Path, sha: str) -> tuple[str, bytes]:
    """Read and validate a loose Git object from ``git_dir/objects``."""
    path = git_dir / "objects" / sha[:2] / sha[2:]
    if not path.is_file():
        raise FileNotFoundError(f"Object {sha} not found at {path}")
    raw = zlib.decompress(path.read_bytes())
    header, sep, content = raw.partition(b"\x00")
    if not sep:
        raise ValueError(f"Object {sha} is missing the null-byte header separator")
    obj_type, size_str = header.decode("ascii").split(" ", 1)
    if not size_str.isdigit():
        raise ValueError(f"Object {sha} has non-numeric size in header: {header!r}")
    size = int(size_str)
    if len(content) != size:
        raise ValueError(f"Object {sha} header says {size} bytes, but body has {len(content)} bytes")
    return obj_type, content


def build_tree_content(entries: list[tuple[str, str, str]]) -> bytes:
    """Encode ``(mode, name, hex_sha)`` tuples in Git's exact tree format and sort order."""
    def sort_key(entry: tuple[str, str, str]) -> bytes:
        mode, name, _sha = entry
        return (name + "/" if mode == "40000" else name).encode("utf-8")

    payload = bytearray()
    for mode, name, sha in sorted(entries, key=sort_key):
        payload.extend(f"{mode} {name}\0".encode("utf-8"))
        payload.extend(bytes.fromhex(sha))
    return bytes(payload)


def parse_tree_content(content: bytes) -> list[tuple[str, str, str]]:
    """Decode raw Git tree bytes into ``[(mode, name, hex_sha), ...]``."""
    out: list[tuple[str, str, str]] = []
    pos = 0
    while pos < len(content):
        space = content.index(b" ", pos)
        nul = content.index(b"\x00", space + 1)
        mode = content[pos:space].decode("ascii")
        name = content[space + 1 : nul].decode("utf-8")
        raw_sha = content[nul + 1 : nul + 21]
        if len(raw_sha) != 20:
            raise ValueError("Truncated SHA-1 inside tree object")
        out.append((mode, name, raw_sha.hex()))
        pos = nul + 21
    return out


def build_commit_content(
    tree_sha: str,
    message: str,
    parents: list[str] | None = None,
    author: str = "Ada Lovelace <ada@example.com> 1700000000 +0000",
    committer: str | None = None,
) -> bytes:
    """Build raw Git commit object bytes."""
    lines = [f"tree {tree_sha}"]
    for parent in parents or []:
        lines.append(f"parent {parent}")
    lines.append(f"author {author}")
    lines.append(f"committer {committer or author}")
    lines.append("")
    if not message.endswith("\n"):
        message += "\n"
    return ("\n".join(lines) + "\n" + message).encode("utf-8")


# --------------------------------------------------------------------------- #
# Pure-Python Git Smart HTTP v1 + Packfile v2 helpers
# --------------------------------------------------------------------------- #
def pkt_line(payload: bytes) -> bytes:
    return f"{len(payload) + 4:04x}".encode("ascii") + payload


def parse_pkt_lines(data: bytes) -> list[bytes | None]:
    packets: list[bytes | None] = []
    pos = 0
    while pos + 4 <= len(data):
        length = int(data[pos : pos + 4].decode("ascii"), 16)
        pos += 4
        if length == 0:
            packets.append(None)
            continue
        if length < 4 or pos + (length - 4) > len(data):
            raise ValueError(f"Malformed pkt-line length {length}")
        packets.append(data[pos : pos + length - 4])
        pos += length - 4
    return packets


def _encode_pack_entry_header(obj_type_id: int, size: int) -> bytes:
    first = (obj_type_id << 4) | (size & 0x0F)
    size >>= 4
    out = bytearray()
    while size:
        out.append(first | 0x80)
        first = size & 0x7F
        size >>= 7
    out.append(first)
    return bytes(out)


def build_packfile(objects: list[tuple[str, bytes]]) -> bytes:
    """Build a valid Git packfile v2 containing ``(obj_type, content)`` entries."""
    buf = bytearray()
    buf.extend(b"PACK")
    buf.extend(struct.pack(">II", 2, len(objects)))
    for obj_type, content in objects:
        type_id = TYPE_TO_ID[obj_type]
        buf.extend(_encode_pack_entry_header(type_id, len(content)))
        buf.extend(zlib.compress(content))
    checksum = hashlib.sha1(buf).digest()
    buf.extend(checksum)
    return bytes(buf)


@contextmanager
def smart_http_server(
    head_sha: str,
    objects: list[tuple[str, bytes]],
    branch: str = "main",
    repo_path: str = "/sample/repo",
) -> Iterator[tuple[str, list[dict]]]:
    """Spin up an offline Git Smart HTTP v1 server on localhost.

    Yields ``(repo_url, requests_log)``.
    """
    pack_bytes = build_packfile(objects)
    requests_log: list[dict] = []
    prefix = repo_path.rstrip("/")

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, format: str, *args) -> None:  # noqa: A002
            return  # keep test output clean

        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            qs = parse_qs(parsed.query)
            requests_log.append({"method": "GET", "path": parsed.path, "query": qs})
            if parsed.path != f"{prefix}/info/refs" or qs.get("service") != ["git-upload-pack"]:
                self.send_response(404)
                self.end_headers()
                return
            body = bytearray()
            body.extend(pkt_line(b"# service=git-upload-pack\n"))
            body.extend(b"0000")
            caps = f"symref=HEAD:refs/heads/{branch} agent=byo-git-test/1.0"
            body.extend(pkt_line(f"{head_sha} HEAD\0{caps}\n".encode("ascii")))
            body.extend(pkt_line(f"{head_sha} refs/heads/{branch}\n".encode("ascii")))
            body.extend(b"0000")
            self.send_response(200)
            self.send_header("Content-Type", "application/x-git-upload-pack-advertisement")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            length = int(self.headers.get("Content-Length", "0"))
            raw_body = self.rfile.read(length)
            requests_log.append({"method": "POST", "path": parsed.path, "body": raw_body})
            if parsed.path != f"{prefix}/git-upload-pack":
                self.send_response(404)
                self.end_headers()
                return
            try:
                packets = parse_pkt_lines(raw_body)
            except ValueError as exc:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(str(exc).encode())
                return
            wants = [
                p.decode("ascii").split()[1]
                for p in packets
                if p and p.startswith(b"want ")
            ]
            has_done = any(p and p.rstrip(b"\n") == b"done" for p in packets)
            if head_sha not in wants or not has_done:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b"Expected pkt-line want <head_sha> and done")
                return
            resp = pkt_line(b"NAK\n") + pack_bytes
            self.send_response(200)
            self.send_header("Content-Type", "application/x-git-upload-pack-result")
            self.send_header("Content-Length", str(len(resp)))
            self.end_headers()
            self.wfile.write(resp)

    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{port}{prefix}", requests_log
    finally:
        httpd.shutdown()
        httpd.server_close()
        thread.join(timeout=2)
