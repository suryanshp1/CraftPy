"""Thread-safe in-memory Redis data store supporting strings, lists, streams, sorted sets, bitmaps, ACL, and Pub/Sub."""

from __future__ import annotations

import fnmatch
import hashlib
import threading
import time
from collections import deque
from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass
class Entry:
    kind: str  # "string", "list", "stream", "zset"
    value: Any
    expiry_ms: float | None = None


@dataclass
class ACLUser:
    name: str
    nopass: bool = True
    passwords: list[str] = field(default_factory=list)  # lowercase sha256 hex digests


def parse_stream_id(raw: str) -> tuple[int, int]:
    if "-" in raw:
        ms_s, seq_s = raw.split("-", 1)
        return int(ms_s), int(seq_s)
    return int(raw), 0


def parse_stream_end_id(raw: str) -> tuple[int, int]:
    if "-" in raw:
        ms_s, seq_s = raw.split("-", 1)
        return int(ms_s), int(seq_s)
    return int(raw), (1 << 63) - 1


class DataStore:
    """Single-lock thread-safe Redis state store with condition variables for blocking ops."""

    def __init__(self):
        self.lock = threading.RLock()
        self.list_cond = threading.Condition(self.lock)
        self.stream_cond = threading.Condition(self.lock)

        self.data: dict[str, Entry] = {}
        self.versions: dict[str, int] = {}

        # Per-key FIFO queue of waiting Event/tokens for BLPOP fairness
        self._list_waiters: dict[str, deque[object]] = {}

        # Pub/Sub: channel -> set of callback(payload_bytes)
        self.channels: dict[str, set[tuple[int, Callable[[bytes], None]]]] = {}

        # ACL users
        self.users: dict[str, ACLUser] = {"default": ACLUser(name="default", nopass=True, passwords=[])}

    # ------------------------------------------------------------------ #
    # Versioning & Expiry
    # ------------------------------------------------------------------ #
    def _bump(self, key: str) -> None:
        self.versions[key] = self.versions.get(key, 0) + 1

    def version_of(self, key: str) -> int:
        with self.lock:
            self._purge_if_expired(key)
            return self.versions.get(key, 0)

    def _purge_if_expired(self, key: str) -> bool:
        entry = self.data.get(key)
        if entry is not None and entry.expiry_ms is not None and time.time() * 1000.0 >= entry.expiry_ms:
            del self.data[key]
            self._bump(key)
            return True
        return False

    def get_entry(self, key: str) -> Entry | None:
        self._purge_if_expired(key)
        return self.data.get(key)

    def key_type(self, key: str) -> str:
        with self.lock:
            entry = self.get_entry(key)
            if entry is None:
                return "none"
            return entry.kind

    def keys(self, pattern: str = "*") -> list[str]:
        with self.lock:
            result = []
            for k in list(self.data.keys()):
                if self._purge_if_expired(k):
                    continue
                if fnmatch.fnmatchcase(k, pattern):
                    result.append(k)
            return result

    def delete(self, *keys: str) -> int:
        removed = 0
        with self.lock:
            for k in keys:
                if self.get_entry(k) is not None:
                    del self.data[k]
                    self._bump(k)
                    removed += 1
        return removed

    # ------------------------------------------------------------------ #
    # Strings & Bitmaps
    # ------------------------------------------------------------------ #
    def set_string(self, key: str, value: bytes, expiry_ms: float | None = None) -> None:
        with self.lock:
            self.data[key] = Entry("string", value, expiry_ms)
            self._bump(key)

    def get_string(self, key: str) -> bytes | None:
        with self.lock:
            entry = self.get_entry(key)
            if entry is None or entry.kind != "string":
                return None
            return entry.value

    def incr(self, key: str) -> int:
        with self.lock:
            entry = self.get_entry(key)
            if entry is None:
                self.data[key] = Entry("string", b"1", None)
                self._bump(key)
                return 1
            if entry.kind != "string":
                raise ValueError("WRONGTYPE Operation against a key holding the wrong kind of value")
            try:
                val = int(entry.value.decode("ascii"))
            except (ValueError, UnicodeDecodeError):
                raise ValueError("ERR value is not an integer or out of range")
            val += 1
            entry.value = str(val).encode("ascii")
            self._bump(key)
            return val

    def setbit(self, key: str, offset: int, bit: int) -> int:
        if offset < 0:
            raise ValueError("ERR bit offset is not an integer or out of range")
        if bit not in (0, 1):
            raise ValueError("ERR bit is not an integer or out of range")
        with self.lock:
            entry = self.get_entry(key)
            if entry is None:
                buf = bytearray()
            elif entry.kind != "string":
                raise ValueError("WRONGTYPE Operation against a key holding the wrong kind of value")
            else:
                buf = bytearray(entry.value)
            byte_idx = offset // 8
            bit_idx = 7 - (offset % 8)
            if byte_idx >= len(buf):
                buf.extend(b"\x00" * (byte_idx + 1 - len(buf)))
            old_bit = (buf[byte_idx] >> bit_idx) & 1
            if bit:
                buf[byte_idx] |= 1 << bit_idx
            else:
                buf[byte_idx] &= ~(1 << bit_idx)
            self.data[key] = Entry("string", bytes(buf), entry.expiry_ms if entry else None)
            self._bump(key)
            return old_bit

    def getbit(self, key: str, offset: int) -> int:
        if offset < 0:
            raise ValueError("ERR bit offset is not an integer or out of range")
        with self.lock:
            entry = self.get_entry(key)
            if entry is None:
                return 0
            if entry.kind != "string":
                raise ValueError("WRONGTYPE Operation against a key holding the wrong kind of value")
            byte_idx = offset // 8
            if byte_idx >= len(entry.value):
                return 0
            bit_idx = 7 - (offset % 8)
            return (entry.value[byte_idx] >> bit_idx) & 1

    def bitcount(self, key: str, start: int | None = None, end: int | None = None, mode: str = "BYTE") -> int:
        with self.lock:
            entry = self.get_entry(key)
            if entry is None:
                return 0
            if entry.kind != "string":
                raise ValueError("WRONGTYPE Operation against a key holding the wrong kind of value")
            raw = entry.value
            if start is None or end is None:
                return sum(b.bit_count() for b in raw)
            if mode.upper() == "BYTE":
                n = len(raw)
                s = start if start >= 0 else max(0, n + start)
                e = end if end >= 0 else n + end
                if e >= n:
                    e = n - 1
                if s > e or n == 0:
                    return 0
                return sum(b.bit_count() for b in raw[s : e + 1])
            # BIT mode
            nbits = len(raw) * 8
            s = start if start >= 0 else max(0, nbits + start)
            e = end if end >= 0 else nbits + end
            if e >= nbits:
                e = nbits - 1
            if s > e or nbits == 0:
                return 0
            count = 0
            for off in range(s, e + 1):
                if (raw[off // 8] >> (7 - (off % 8))) & 1:
                    count += 1
            return count

    def bitop(self, op: str, dest: str, keys: list[str]) -> int:
        op_u = op.upper()
        with self.lock:
            buffers: list[bytes] = []
            for k in keys:
                e = self.get_entry(k)
                if e is None:
                    buffers.append(b"")
                elif e.kind != "string":
                    raise ValueError("WRONGTYPE Operation against a key holding the wrong kind of value")
                else:
                    buffers.append(e.value)
            if op_u == "NOT":
                if len(buffers) != 1:
                    raise ValueError("ERR BITOP NOT must be called with a single source key.")
                res = bytes((~b) & 0xFF for b in buffers[0])
            else:
                max_len = max((len(b) for b in buffers), default=0)
                if max_len == 0:
                    if dest in self.data:
                        del self.data[dest]
                        self._bump(dest)
                    return 0
                out = bytearray(max_len)
                for i in range(max_len):
                    if op_u == "AND":
                        val = 0xFF
                        for b in buffers:
                            val &= b[i] if i < len(b) else 0
                    elif op_u == "OR":
                        val = 0
                        for b in buffers:
                            val |= b[i] if i < len(b) else 0
                    elif op_u == "XOR":
                        val = 0
                        for b in buffers:
                            val ^= b[i] if i < len(b) else 0
                    else:
                        raise ValueError("ERR syntax error")
                    out[i] = val
                res = bytes(out)
            if len(res) == 0:
                if dest in self.data:
                    del self.data[dest]
                self._bump(dest)
                return 0
            self.data[dest] = Entry("string", res, None)
            self._bump(dest)
            return len(res)

    # ------------------------------------------------------------------ #
    # Lists
    # ------------------------------------------------------------------ #
    def rpush(self, key: str, values: list[bytes]) -> int:
        with self.list_cond:
            entry = self.get_entry(key)
            if entry is None:
                entry = Entry("list", [])
                self.data[key] = entry
            elif entry.kind != "list":
                raise ValueError("WRONGTYPE Operation against a key holding the wrong kind of value")
            entry.value.extend(values)
            self._bump(key)
            n = len(entry.value)
            self.list_cond.notify_all()
            return n

    def lpush(self, key: str, values: list[bytes]) -> int:
        with self.list_cond:
            entry = self.get_entry(key)
            if entry is None:
                entry = Entry("list", [])
                self.data[key] = entry
            elif entry.kind != "list":
                raise ValueError("WRONGTYPE Operation against a key holding the wrong kind of value")
            for v in values:
                entry.value.insert(0, v)
            self._bump(key)
            n = len(entry.value)
            self.list_cond.notify_all()
            return n

    def lrange(self, key: str, start: int, stop: int) -> list[bytes]:
        with self.lock:
            entry = self.get_entry(key)
            if entry is None:
                return []
            if entry.kind != "list":
                raise ValueError("WRONGTYPE Operation against a key holding the wrong kind of value")
            lst = entry.value
            n = len(lst)
            s = start if start >= 0 else n + start
            e = stop if stop >= 0 else n + stop
            if s < 0:
                s = 0
            if e >= n:
                e = n - 1
            if s > e or s >= n:
                return []
            return list(lst[s : e + 1])

    def llen(self, key: str) -> int:
        with self.lock:
            entry = self.get_entry(key)
            if entry is None:
                return 0
            if entry.kind != "list":
                raise ValueError("WRONGTYPE Operation against a key holding the wrong kind of value")
            return len(entry.value)

    def lpop(self, key: str, count: int | None = None):
        with self.lock:
            entry = self.get_entry(key)
            if entry is None or (entry.kind == "list" and not entry.value):
                return None
            if entry.kind != "list":
                raise ValueError("WRONGTYPE Operation against a key holding the wrong kind of value")
            lst: list[bytes] = entry.value
            if count is None:
                val = lst.pop(0)
                if not lst:
                    del self.data[key]
                self._bump(key)
                return val
            if count <= 0:
                return []
            taken = lst[:count]
            del lst[:count]
            if not lst:
                del self.data[key]
            self._bump(key)
            return taken

    def blpop(self, keys: list[str], timeout: float) -> tuple[str, bytes] | None:
        token = object()
        deadline = None if timeout == 0 else time.monotonic() + timeout
        with self.list_cond:
            for k in keys:
                self._list_waiters.setdefault(k, deque()).append(token)
            try:
                while True:
                    for k in keys:
                        entry = self.get_entry(k)
                        if entry is not None and entry.kind == "list" and entry.value:
                            waiters = self._list_waiters.get(k)
                            # Allow FIFO head waiter (or remove dead tokens)
                            if not waiters or waiters[0] is token:
                                val = entry.value.pop(0)
                                if not entry.value:
                                    del self.data[k]
                                self._bump(k)
                                return k, val
                    if deadline is not None:
                        rem = deadline - time.monotonic()
                        if rem <= 0:
                            return None
                        self.list_cond.wait(timeout=rem)
                    else:
                        self.list_cond.wait()
            finally:
                for k in keys:
                    q = self._list_waiters.get(k)
                    if q:
                        try:
                            q.remove(token)
                        except ValueError:
                            pass
                        if not q:
                            del self._list_waiters[k]
                self.list_cond.notify_all()

    # ------------------------------------------------------------------ #
    # Streams
    # ------------------------------------------------------------------ #
    def xadd(self, key: str, entry_id: str, fields: list[tuple[bytes, bytes]]) -> str:
        with self.stream_cond:
            entry = self.get_entry(key)
            if entry is None:
                items: list[tuple[tuple[int, int], str, list[tuple[bytes, bytes]]]] = []
                entry = Entry("stream", items)
                self.data[key] = entry
            elif entry.kind != "stream":
                raise ValueError("WRONGTYPE Operation against a key holding the wrong kind of value")
            items = entry.value
            last_ms, last_seq = items[-1][0] if items else (0, 0)
            has_items = bool(items)

            if entry_id == "*":
                ms = int(time.time() * 1000.0)
                if has_items and (ms < last_ms or (ms == last_ms)):
                    ms, seq = last_ms, last_seq + 1
                else:
                    seq = 0 if ms > 0 else 1
            elif entry_id.endswith("-*"):
                ms = int(entry_id[:-2])
                if has_items and ms == last_ms:
                    seq = last_seq + 1
                elif ms == 0:
                    seq = 1
                else:
                    seq = 0
                if has_items and (ms, seq) <= (last_ms, last_seq):
                    raise ValueError(
                        "ERR The ID specified in XADD is equal or smaller than the target stream top item"
                    )
            else:
                ms, seq = parse_stream_id(entry_id)
                if (ms, seq) <= (0, 0):
                    raise ValueError("ERR The ID specified in XADD must be greater than 0-0")
                if has_items and (ms, seq) <= (last_ms, last_seq):
                    raise ValueError(
                        "ERR The ID specified in XADD is equal or smaller than the target stream top item"
                    )

            final_id = f"{ms}-{seq}"
            items.append(((ms, seq), final_id, fields))
            self._bump(key)
            self.stream_cond.notify_all()
            return final_id

    def xrange(self, key: str, start: str, end: str) -> list[list[Any]]:
        with self.lock:
            entry = self.get_entry(key)
            if entry is None:
                return []
            if entry.kind != "stream":
                raise ValueError("WRONGTYPE Operation against a key holding the wrong kind of value")
            start_t = (0, 0) if start == "-" else parse_stream_id(start)
            end_t = ((1 << 63) - 1, (1 << 63) - 1) if end == "+" else parse_stream_end_id(end)
            out = []
            for id_t, id_s, fields in entry.value:
                if start_t <= id_t <= end_t:
                    flat = []
                    for fk, fv in fields:
                        flat.append(fk)
                        flat.append(fv)
                    out.append([id_s.encode("ascii"), flat])
            return out

    def xread(
        self,
        streams: list[tuple[str, str]],
        block_ms: int | None = None,
    ) -> list[list[Any]] | None:
        with self.stream_cond:
            # Resolve "$" snapshots at arrival time
            resolved: list[tuple[str, tuple[int, int]]] = []
            for key, id_s in streams:
                if id_s == "$":
                    entry = self.get_entry(key)
                    if entry is not None and entry.kind == "stream" and entry.value:
                        resolved.append((key, entry.value[-1][0]))
                    else:
                        resolved.append((key, (0, 0)))
                else:
                    resolved.append((key, parse_stream_id(id_s)))

            def _collect() -> list[list[Any]]:
                res = []
                for key, start_t in resolved:
                    entry = self.get_entry(key)
                    if entry is None or entry.kind != "stream":
                        continue
                    matches = []
                    for id_t, id_s, fields in entry.value:
                        if id_t > start_t:
                            flat = []
                            for fk, fv in fields:
                                flat.append(fk)
                                flat.append(fv)
                            matches.append([id_s.encode("ascii"), flat])
                    if matches:
                        res.append([key.encode("utf-8"), matches])
                return res

            result = _collect()
            if result or block_ms is None:
                return result if result else None

            deadline = None if block_ms == 0 else time.monotonic() + (block_ms / 1000.0)
            while True:
                if deadline is not None:
                    rem = deadline - time.monotonic()
                    if rem <= 0:
                        return None
                    self.stream_cond.wait(timeout=rem)
                else:
                    self.stream_cond.wait()
                result = _collect()
                if result:
                    return result

    # ------------------------------------------------------------------ #
    # Sorted Sets (also backs Geospatial)
    # ------------------------------------------------------------------ #
    def _sorted_items(self, zmap: dict[str, float]) -> list[tuple[float, str]]:
        return sorted(((score, member) for member, score in zmap.items()), key=lambda p: (p[0], p[1]))

    def zadd(self, key: str, pairs: list[tuple[float, str]]) -> int:
        with self.lock:
            entry = self.get_entry(key)
            if entry is None:
                zmap: dict[str, float] = {}
                self.data[key] = Entry("zset", zmap)
            elif entry.kind != "zset":
                raise ValueError("WRONGTYPE Operation against a key holding the wrong kind of value")
            else:
                zmap = entry.value
            added = 0
            for score, member in pairs:
                if member not in zmap:
                    added += 1
                zmap[member] = score
            self._bump(key)
            return added

    def zrank(self, key: str, member: str) -> int | None:
        with self.lock:
            entry = self.get_entry(key)
            if entry is None or entry.kind != "zset":
                return None
            for idx, (_, m) in enumerate(self._sorted_items(entry.value)):
                if m == member:
                    return idx
            return None

    def zrange(self, key: str, start: int, stop: int) -> list[str]:
        with self.lock:
            entry = self.get_entry(key)
            if entry is None or entry.kind != "zset":
                return []
            items = self._sorted_items(entry.value)
            n = len(items)
            s = start if start >= 0 else n + start
            e = stop if stop >= 0 else n + stop
            if s < 0:
                s = 0
            if e >= n:
                e = n - 1
            if s > e or s >= n:
                return []
            return [m for _, m in items[s : e + 1]]

    def zcard(self, key: str) -> int:
        with self.lock:
            entry = self.get_entry(key)
            if entry is None or entry.kind != "zset":
                return 0
            return len(entry.value)

    def zscore(self, key: str, member: str) -> float | None:
        with self.lock:
            entry = self.get_entry(key)
            if entry is None or entry.kind != "zset":
                return None
            return entry.value.get(member)

    def zrem(self, key: str, members: list[str]) -> int:
        with self.lock:
            entry = self.get_entry(key)
            if entry is None or entry.kind != "zset":
                return 0
            zmap: dict[str, float] = entry.value
            removed = 0
            for m in members:
                if m in zmap:
                    del zmap[m]
                    removed += 1
            if removed:
                if not zmap:
                    del self.data[key]
                self._bump(key)
            return removed

    def zall(self, key: str) -> dict[str, float]:
        with self.lock:
            entry = self.get_entry(key)
            if entry is None or entry.kind != "zset":
                return {}
            return dict(entry.value)

    # ------------------------------------------------------------------ #
    # Pub/Sub
    # ------------------------------------------------------------------ #
    def subscribe(self, client_id: int, sender: Callable[[bytes], None], channel: str) -> None:
        with self.lock:
            self.channels.setdefault(channel, set()).add((client_id, sender))

    def unsubscribe(self, client_id: int, channel: str) -> None:
        with self.lock:
            subs = self.channels.get(channel)
            if not subs:
                return
            to_remove = [p for p in subs if p[0] == client_id]
            for p in to_remove:
                subs.discard(p)
            if not subs:
                del self.channels[channel]

    def publish(self, channel: str, payload: bytes) -> int:
        with self.lock:
            targets = list(self.channels.get(channel, ()))
        delivered = 0
        for _, sender in targets:
            try:
                sender(payload)
                delivered += 1
            except OSError:
                pass
        return delivered

    # ------------------------------------------------------------------ #
    # ACL
    # ------------------------------------------------------------------ #
    def acl_getuser(self, name: str) -> ACLUser | None:
        with self.lock:
            return self.users.get(name)

    def acl_setuser(self, name: str, rules: list[str]) -> None:
        with self.lock:
            user = self.users.get(name)
            if user is None:
                user = ACLUser(name=name, nopass=False, passwords=[])
                self.users[name] = user
            for rule in rules:
                if rule.startswith(">"):
                    pw = rule[1:]
                    digest = hashlib.sha256(pw.encode("utf-8")).hexdigest()
                    if digest not in user.passwords:
                        user.passwords.append(digest)
                    user.nopass = False
                elif rule == "nopass":
                    user.passwords.clear()
                    user.nopass = True
                elif rule == "resetpass":
                    user.passwords.clear()
                    user.nopass = False

    def acl_auth(self, username: str, password: str) -> bool:
        with self.lock:
            user = self.users.get(username)
            if user is None:
                return False
            if user.nopass:
                return True
            digest = hashlib.sha256(password.encode("utf-8")).hexdigest()
            return digest in user.passwords

    def default_requires_auth(self) -> bool:
        with self.lock:
            return not self.users["default"].nopass
