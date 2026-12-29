"""Reference solution for Build your own Git (all stages, stdlib only)."""

from __future__ import annotations

import hashlib
import os
import stat
import struct
import sys
import time
import urllib.request
import zlib
from pathlib import Path

OBJ_COMMIT = 1
OBJ_TREE = 2
OBJ_BLOB = 3
OBJ_TAG = 4
OBJ_OFS_DELTA = 6
OBJ_REF_DELTA = 7

OBJ_TYPE_NAMES = {
    OBJ_COMMIT: "commit",
    OBJ_TREE: "tree",
    OBJ_BLOB: "blob",
    OBJ_TAG: "tag",
}


# --------------------------------------------------------------------------- #
# Loose object storage (.git/objects/<aa>/<bbbb...>)
# --------------------------------------------------------------------------- #
def object_path(sha: str, git_dir: Path = Path(".git")) -> Path:
    return git_dir / "objects" / sha[:2] / sha[2:]


def write_object(obj_type: str, content: bytes, git_dir: Path = Path(".git"), write: bool = True) -> str:
    store = f"{obj_type} {len(content)}\0".encode("ascii") + content
    sha = hashlib.sha1(store).hexdigest()
    if write:
        path = object_path(sha, git_dir)
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            path.write_bytes(zlib.compress(store))
    return sha


def read_object(sha: str, git_dir: Path = Path(".git")) -> tuple[str, bytes]:
    path = object_path(sha, git_dir)
    raw = zlib.decompress(path.read_bytes())
    header, sep, content = raw.partition(b"\x00")
    if not sep:
        raise ValueError(f"Corrupt git object {sha}: missing null separator")
    obj_type, size_str = header.decode("ascii").split(" ", 1)
    size = int(size_str)
    if len(content) != size:
        raise ValueError(f"Corrupt git object {sha}: expected {size} bytes, got {len(content)}")
    return obj_type, content


# --------------------------------------------------------------------------- #
# Stage 1: init
# --------------------------------------------------------------------------- #
def cmd_init(git_dir: Path = Path(".git")) -> None:
    (git_dir / "objects").mkdir(parents=True, exist_ok=True)
    (git_dir / "refs" / "heads").mkdir(parents=True, exist_ok=True)
    (git_dir / "HEAD").write_text("ref: refs/heads/main\n", encoding="ascii")
    print("Initialized git directory")


# --------------------------------------------------------------------------- #
# Stage 2: cat-file -p <sha>
# --------------------------------------------------------------------------- #
def cmd_cat_file(args: list[str]) -> None:
    if len(args) == 2 and args[0] == "-p":
        _obj_type, content = read_object(args[1])
        sys.stdout.buffer.write(content)
        return
    if len(args) == 2 and args[0] == "-t":
        obj_type, _content = read_object(args[1])
        print(obj_type)
        return
    raise SystemExit("Usage: cat-file -p <object-sha>")


# --------------------------------------------------------------------------- #
# Stage 3: hash-object [-w] <file>
# --------------------------------------------------------------------------- #
def cmd_hash_object(args: list[str]) -> None:
    write = False
    file_path = None
    for arg in args:
        if arg == "-w":
            write = True
        elif file_path is None:
            file_path = arg
        else:
            raise SystemExit("Usage: hash-object [-w] <file>")
    if file_path is None:
        raise SystemExit("Usage: hash-object [-w] <file>")
    data = Path(file_path).read_bytes()
    print(write_object("blob", data, write=write))


# --------------------------------------------------------------------------- #
# Stage 4: ls-tree [--name-only] <sha>
# --------------------------------------------------------------------------- #
def parse_tree(content: bytes) -> list[tuple[str, str, str]]:
    """Return list of (mode, name, hex_sha) tuples from a raw tree object body."""
    entries: list[tuple[str, str, str]] = []
    pos = 0
    total = len(content)
    while pos < total:
        space = content.index(b" ", pos)
        nul = content.index(b"\x00", space + 1)
        mode = content[pos:space].decode("ascii")
        name = content[space + 1 : nul].decode("utf-8")
        raw_sha = content[nul + 1 : nul + 21]
        if len(raw_sha) != 20:
            raise ValueError("Truncated SHA-1 in tree object")
        entries.append((mode, name, raw_sha.hex()))
        pos = nul + 21
    return entries


def cmd_ls_tree(args: list[str]) -> None:
    name_only = False
    tree_sha = None
    for arg in args:
        if arg == "--name-only":
            name_only = True
        elif tree_sha is None:
            tree_sha = arg
        else:
            raise SystemExit("Usage: ls-tree [--name-only] <tree-sha>")
    if tree_sha is None:
        raise SystemExit("Usage: ls-tree [--name-only] <tree-sha>")
    obj_type, content = read_object(tree_sha)
    if obj_type != "tree":
        raise SystemExit(f"Object {tree_sha} is a {obj_type}, not a tree")
    for mode, name, sha in parse_tree(content):
        if name_only:
            print(name)
        else:
            entry_type = "tree" if mode == "40000" else "blob"
            print(f"{mode.zfill(6)} {entry_type} {sha}\t{name}")


# --------------------------------------------------------------------------- #
# Stage 5: write-tree
# --------------------------------------------------------------------------- #
def write_tree_recursive(directory: Path, git_dir: Path = Path(".git")) -> str:
    items: list[tuple[str, str, str, str]] = []  # (sort_key, mode, name, hex_sha)
    for entry in os.scandir(directory):
        if entry.name == ".git":
            continue
        entry_path = Path(entry.path)
        st = entry.stat(follow_symlinks=False)
        if stat.S_ISLNK(st.st_mode):
            target = os.readlink(entry_path).encode("utf-8")
            sha = write_object("blob", target, git_dir)
            items.append((entry.name, "120000", entry.name, sha))
        elif stat.S_ISDIR(st.st_mode):
            sub_sha = write_tree_recursive(entry_path, git_dir)
            if sub_sha:
                items.append((entry.name + "/", "40000", entry.name, sub_sha))
        elif stat.S_ISREG(st.st_mode):
            data = entry_path.read_bytes()
            sha = write_object("blob", data, git_dir)
            is_exec = (os.name != "nt") and bool(st.st_mode & 0o111)
            mode = "100755" if is_exec else "100644"
            items.append((entry.name, mode, entry.name, sha))

    if directory != Path(".") and not items:
        return ""

    items.sort(key=lambda item: item[0].encode("utf-8"))
    payload = bytearray()
    for _sort_key, mode, name, sha in items:
        payload.extend(f"{mode} {name}\0".encode("utf-8"))
        payload.extend(bytes.fromhex(sha))
    return write_object("tree", bytes(payload), git_dir)


def cmd_write_tree() -> None:
    print(write_tree_recursive(Path(".")))


# --------------------------------------------------------------------------- #
# Stage 6: commit-tree <tree_sha> [-p <parent_sha>] -m <message>
# --------------------------------------------------------------------------- #
def cmd_commit_tree(args: list[str]) -> None:
    if not args:
        raise SystemExit("Usage: commit-tree <tree-sha> [-p <parent-sha>] -m <message>")
    tree_sha: str | None = None
    parents: list[str] = []
    message: str | None = None
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "-p":
            i += 1
            parents.append(args[i])
        elif arg == "-m":
            i += 1
            message = args[i]
        elif tree_sha is None:
            tree_sha = arg
        else:
            raise SystemExit(f"Unexpected argument: {arg}")
        i += 1

    if tree_sha is None or message is None:
        raise SystemExit("Usage: commit-tree <tree-sha> [-p <parent-sha>] -m <message>")

    timestamp = int(time.time())
    tz = time.strftime("%z") or "+0000"
    author_name = os.environ.get("GIT_AUTHOR_NAME", "Learner")
    author_email = os.environ.get("GIT_AUTHOR_EMAIL", "learner@example.com")
    committer_name = os.environ.get("GIT_COMMITTER_NAME", author_name)
    committer_email = os.environ.get("GIT_COMMITTER_EMAIL", author_email)

    lines = [f"tree {tree_sha}"]
    for p in parents:
        lines.append(f"parent {p}")
    lines.append(f"author {author_name} <{author_email}> {timestamp} {tz}")
    lines.append(f"committer {committer_name} <{committer_email}> {timestamp} {tz}")
    lines.append("")
    if not message.endswith("\n"):
        message += "\n"
    payload = ("\n".join(lines) + "\n" + message).encode("utf-8")
    print(write_object("commit", payload))


# --------------------------------------------------------------------------- #
# Stage 7: clone <url> <dir> (Git Smart HTTP v1 + packfile v2)
# --------------------------------------------------------------------------- #
def pkt_line(payload: bytes) -> bytes:
    return f"{len(payload) + 4:04x}".encode("ascii") + payload


def parse_pkt_lines(data: bytes) -> list[bytes | None]:
    """Parse pkt-line stream into payloads (`None` represents a 0000 flush packet)."""
    packets: list[bytes | None] = []
    pos = 0
    while pos + 4 <= len(data):
        length = int(data[pos : pos + 4].decode("ascii"), 16)
        pos += 4
        if length == 0:
            packets.append(None)
            continue
        if length < 4 or pos + (length - 4) > len(data):
            raise ValueError(f"Invalid pkt-line length {length}")
        packets.append(data[pos : pos + length - 4])
        pos += length - 4
    return packets


def discover_refs(repo_url: str) -> tuple[dict[str, str], str | None]:
    base = repo_url.rstrip("/")
    url = f"{base}/info/refs?service=git-upload-pack"
    with urllib.request.urlopen(url, timeout=15) as resp:
        data = resp.read()

    refs: dict[str, str] = {}
    head_symref: str | None = None
    for pkt in parse_pkt_lines(data):
        if pkt is None or pkt.startswith(b"# service="):
            continue
        line = pkt.rstrip(b"\n")
        if b"\x00" in line:
            head_part, caps_part = line.split(b"\x00", 1)
            for cap in caps_part.decode("utf-8", errors="replace").split(" "):
                if cap.startswith("symref=HEAD:"):
                    head_symref = cap.split(":", 1)[1]
        else:
            head_part = line
        sha_bytes, _, ref_bytes = head_part.partition(b" ")
        if ref_bytes:
            refs[ref_bytes.decode("utf-8")] = sha_bytes.decode("ascii")
    return refs, head_symref


def fetch_packfile(repo_url: str, want_sha: str) -> bytes:
    base = repo_url.rstrip("/")
    url = f"{base}/git-upload-pack"
    body = pkt_line(f"want {want_sha}\n".encode("ascii")) + b"0000" + pkt_line(b"done\n")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/x-git-upload-pack-request"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        raw = resp.read()
    pack_idx = raw.find(b"PACK")
    if pack_idx < 0:
        raise ValueError("Server response did not contain a PACK stream")
    return raw[pack_idx:]


def read_varint_size(buf: bytes, pos: int) -> tuple[int, int]:
    """Read Git's little-endian 7-bit-per-byte variable integer (used in deltas)."""
    value = 0
    shift = 0
    while True:
        b = buf[pos]
        pos += 1
        value |= (b & 0x7F) << shift
        if not (b & 0x80):
            return value, pos
        shift += 7


def apply_delta(base: bytes, delta: bytes) -> bytes:
    """Apply a Git packfile delta instruction stream to ``base``."""
    _src_size, pos = read_varint_size(delta, 0)
    dst_size, pos = read_varint_size(delta, pos)
    out = bytearray()
    while pos < len(delta):
        cmd = delta[pos]
        pos += 1
        if cmd & 0x80:  # copy instruction
            offset = 0
            size = 0
            if cmd & 0x01:
                offset |= delta[pos]
                pos += 1
            if cmd & 0x02:
                offset |= delta[pos] << 8
                pos += 1
            if cmd & 0x04:
                offset |= delta[pos] << 16
                pos += 1
            if cmd & 0x08:
                offset |= delta[pos] << 24
                pos += 1
            if cmd & 0x10:
                size |= delta[pos]
                pos += 1
            if cmd & 0x20:
                size |= delta[pos] << 8
                pos += 1
            if cmd & 0x40:
                size |= delta[pos] << 16
                pos += 1
            if size == 0:
                size = 0x10000
            out.extend(base[offset : offset + size])
        elif cmd > 0:  # insert instruction
            out.extend(delta[pos : pos + cmd])
            pos += cmd
        else:
            raise ValueError("Invalid delta command byte 0x00")
    if len(out) != dst_size:
        raise ValueError(f"Delta result size mismatch: expected {dst_size}, got {len(out)}")
    return bytes(out)


def unpack_packfile(pack: bytes, git_dir: Path) -> int:
    if len(pack) < 32 or pack[:4] != b"PACK":
        raise ValueError("Invalid packfile header")
    expected_checksum = pack[-20:]
    actual_checksum = hashlib.sha1(pack[:-20]).digest()
    if actual_checksum != expected_checksum:
        raise ValueError("Packfile SHA-1 checksum mismatch")

    version, count = struct.unpack(">II", pack[4:12])
    if version not in (2, 3):
        raise ValueError(f"Unsupported packfile version: {version}")

    pos = 12
    by_offset: dict[int, tuple[str, bytes]] = {}
    by_sha: dict[str, tuple[str, bytes]] = {}

    for _ in range(count):
        entry_start = pos
        b = pack[pos]
        pos += 1
        obj_type_id = (b >> 4) & 0x07
        _size = b & 0x0F
        shift = 4
        while b & 0x80:
            b = pack[pos]
            pos += 1
            _size |= (b & 0x7F) << shift
            shift += 7

        base_obj: tuple[str, bytes] | None = None
        if obj_type_id == OBJ_OFS_DELTA:
            b = pack[pos]
            pos += 1
            back = b & 0x7F
            while b & 0x80:
                b = pack[pos]
                pos += 1
                back = ((back + 1) << 7) | (b & 0x7F)
            base_obj = by_offset[entry_start - back]
        elif obj_type_id == OBJ_REF_DELTA:
            base_sha = pack[pos : pos + 20].hex()
            pos += 20
            if base_sha in by_sha:
                base_obj = by_sha[base_sha]
            else:
                base_obj = read_object(base_sha, git_dir)

        decomp = zlib.decompressobj()
        data = decomp.decompress(pack[pos:])
        data += decomp.flush()
        consumed = len(pack) - pos - len(decomp.unused_data)
        pos += consumed

        if obj_type_id in (OBJ_OFS_DELTA, OBJ_REF_DELTA):
            assert base_obj is not None
            obj_type, base_data = base_obj
            content = apply_delta(base_data, data)
        else:
            obj_type = OBJ_TYPE_NAMES[obj_type_id]
            content = data

        sha = write_object(obj_type, content, git_dir)
        by_offset[entry_start] = (obj_type, content)
        by_sha[sha] = (obj_type, content)

    return count


def checkout_tree(tree_sha: str, target_dir: Path, git_dir: Path) -> None:
    target_dir.mkdir(parents=True, exist_ok=True)
    obj_type, content = read_object(tree_sha, git_dir)
    if obj_type != "tree":
        raise ValueError(f"Expected tree object {tree_sha}, got {obj_type}")
    for mode, name, sha in parse_tree(content):
        dest = target_dir / name
        if mode == "40000":
            checkout_tree(sha, dest, git_dir)
        else:
            b_type, blob_data = read_object(sha, git_dir)
            if b_type != "blob":
                raise ValueError(f"Expected blob object {sha}, got {b_type}")
            dest.write_bytes(blob_data)
            if mode == "100755" and os.name != "nt":
                dest.chmod(0o755)


def cmd_clone(args: list[str]) -> None:
    if len(args) != 2:
        raise SystemExit("Usage: clone <url> <directory>")
    repo_url, dest_str = args
    dest = Path(dest_str)
    git_dir = dest / ".git"
    dest.mkdir(parents=True, exist_ok=True)
    (git_dir / "objects").mkdir(parents=True, exist_ok=True)
    (git_dir / "refs" / "heads").mkdir(parents=True, exist_ok=True)

    refs, head_symref = discover_refs(repo_url)
    head_sha = refs.get("HEAD") or (refs.get(head_symref) if head_symref else None)
    if head_sha is None:
        head_sha = next(iter(refs.values()), None)
    if head_sha is None:
        raise RuntimeError("Remote repository has no refs to clone")

    pack = fetch_packfile(repo_url, head_sha)
    unpack_packfile(pack, git_dir)

    branch_ref = head_symref or "refs/heads/main"
    ref_path = git_dir / branch_ref
    ref_path.parent.mkdir(parents=True, exist_ok=True)
    ref_path.write_text(head_sha + "\n", encoding="ascii")
    (git_dir / "HEAD").write_text(f"ref: {branch_ref}\n", encoding="ascii")

    commit_type, commit_body = read_object(head_sha, git_dir)
    if commit_type != "commit":
        raise RuntimeError(f"HEAD ({head_sha}) is not a commit object")
    first_line = commit_body.decode("utf-8").splitlines()[0]
    if not first_line.startswith("tree "):
        raise RuntimeError(f"Invalid commit header: {first_line!r}")
    root_tree_sha = first_line.split(" ", 1)[1].strip()
    checkout_tree(root_tree_sha, dest, git_dir)


# --------------------------------------------------------------------------- #
# CLI entry point
# --------------------------------------------------------------------------- #
def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python -m app.main <command> [args...]")
    command = sys.argv[1]
    rest = sys.argv[2:]
    if command == "init":
        cmd_init()
    elif command == "cat-file":
        cmd_cat_file(rest)
    elif command == "hash-object":
        cmd_hash_object(rest)
    elif command == "ls-tree":
        cmd_ls_tree(rest)
    elif command == "write-tree":
        cmd_write_tree()
    elif command == "commit-tree":
        cmd_commit_tree(rest)
    elif command == "clone":
        cmd_clone(rest)
    else:
        raise SystemExit(f"Unknown command: {command}")


if __name__ == "__main__":
    main()
