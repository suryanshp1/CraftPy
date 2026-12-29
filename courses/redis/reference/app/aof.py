"""Append-Only File (AOF) persistence manager."""

from __future__ import annotations

import os
import threading
from typing import Callable

from .resp import encode_command

WRITE_COMMANDS = frozenset(
    {
        "SET",
        "DEL",
        "INCR",
        "DECR",
        "RPUSH",
        "LPUSH",
        "LPOP",
        "XADD",
        "ZADD",
        "ZREM",
        "SETBIT",
        "BITOP",
        "GEOADD",
    }
)


def _parse_resp_stream(data: bytes) -> list[list[bytes]]:
    """Parse concatenated RESP2 array commands from an AOF file buffer."""
    cmds: list[list[bytes]] = []
    pos = 0
    n = len(data)
    while pos < n:
        if data[pos : pos + 1] != b"*":
            # skip stray whitespace/newlines
            nl = data.find(b"\r\n", pos)
            if nl == -1:
                break
            pos = nl + 2
            continue
        nl = data.find(b"\r\n", pos)
        if nl == -1:
            break
        try:
            count = int(data[pos + 1 : nl])
        except ValueError:
            break
        pos = nl + 2
        args: list[bytes] = []
        complete = True
        for _ in range(count):
            if pos >= n or data[pos : pos + 1] != b"$":
                complete = False
                break
            nl2 = data.find(b"\r\n", pos)
            if nl2 == -1:
                complete = False
                break
            length = int(data[pos + 1 : nl2])
            pos = nl2 + 2
            if pos + length + 2 > n:
                complete = False
                break
            args.append(data[pos : pos + length])
            pos += length + 2
        if not complete:
            break
        cmds.append(args)
    return cmds


class AOFManager:
    """Manages Redis multi-part AOF directory, manifest, logging, and startup replay."""

    def __init__(
        self,
        directory: str,
        appendonly: str = "no",
        appenddirname: str = "appendonlydir",
        appendfilename: str = "appendonly.aof",
        appendfsync: str = "everysec",
    ):
        self.directory = directory
        self.appendonly = appendonly.lower()
        self.appenddirname = appenddirname
        self.appendfilename = appendfilename
        self.appendfsync = appendfsync.lower()
        self.enabled = self.appendonly == "yes"
        self._lock = threading.Lock()
        self._file = None

        self.aof_dir = os.path.join(self.directory, self.appenddirname)
        self.incr_filename = f"{self.appendfilename}.1.incr.aof"
        self.incr_path = os.path.join(self.aof_dir, self.incr_filename)
        self.manifest_path = os.path.join(self.aof_dir, f"{self.appendfilename}.manifest")

    def init_files(self) -> None:
        if not self.enabled:
            return
        os.makedirs(self.aof_dir, exist_ok=True)
        if not os.path.exists(self.manifest_path):
            with open(self.manifest_path, "w", encoding="utf-8") as mf:
                mf.write(f"file {self.incr_filename} seq 1 type i\n")
        if not os.path.exists(self.incr_path):
            with open(self.incr_path, "ab"):
                pass
        self._file = open(self.incr_path, "ab")

    def replay(self, exec_fn: Callable[[list[bytes]], None]) -> int:
        if not self.enabled:
            return 0
        files_to_replay: list[str] = []
        if os.path.isfile(self.manifest_path):
            with open(self.manifest_path, "r", encoding="utf-8") as mf:
                for line in mf:
                    parts = line.strip().split()
                    if len(parts) >= 2 and parts[0] == "file":
                        files_to_replay.append(os.path.join(self.aof_dir, parts[1]))
        if not files_to_replay and os.path.isfile(self.incr_path):
            files_to_replay.append(self.incr_path)

        replayed = 0
        for fpath in files_to_replay:
            if not os.path.isfile(fpath):
                continue
            with open(fpath, "rb") as f:
                raw = f.read()
            for cmd in _parse_resp_stream(raw):
                if cmd:
                    exec_fn(cmd)
                    replayed += 1
        return replayed

    def append(self, args: list[bytes]) -> None:
        if not self.enabled or not args or self._file is None:
            return
        cmd = args[0].decode("ascii", errors="ignore").upper()
        if cmd not in WRITE_COMMANDS:
            return
        payload = encode_command(*args)
        with self._lock:
            self._file.write(payload)
            self._file.flush()
            if self.appendfsync == "always":
                os.fsync(self._file.fileno())

    def close(self) -> None:
        with self._lock:
            if self._file is not None:
                try:
                    self._file.flush()
                    self._file.close()
                finally:
                    self._file = None
