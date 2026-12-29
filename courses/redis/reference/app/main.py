"""Reference solution for Build your own Redis (all 124 stages)."""

from __future__ import annotations

import argparse
import os
import signal
import socket
import sys
import threading
import time
from dataclasses import dataclass, field
from typing import Any

from .aof import AOFManager
from .geo import convert_distance, decode_geohash, distance_m, encode_geohash, validate_coords
from .rdb import EMPTY_RDB_BYTES, load_rdb
from .replication import ReplicationManager, start_replica_loop
from .resp import NULL_ARRAY, RespError, RespReader, SimpleString, encode
from .store import DataStore

PROPAGATED_COMMANDS = frozenset(
    {
        "SET",
        "DEL",
        "INCR",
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


def _format_score(score: float) -> str:
    return format(score, ".17g")


@dataclass
class ClientState:
    client_id: int
    sock: socket.socket
    send_lock: threading.Lock = field(default_factory=threading.Lock)
    in_multi: bool = False
    tx_queue: list[list[bytes]] = field(default_factory=list)
    watched: dict[str, int] = field(default_factory=dict)
    subscriptions: set[str] = field(default_factory=set)
    authed: bool = True
    username: str = "default"
    is_replica: bool = False

    def send(self, payload: bytes) -> None:
        with self.send_lock:
            self.sock.sendall(payload)


class RedisServer:
    def __init__(
        self,
        port: int = 6379,
        directory: str = ".",
        dbfilename: str = "dump.rdb",
        appendonly: str = "no",
        appenddirname: str = "appendonlydir",
        appendfilename: str = "appendonly.aof",
        appendfsync: str = "everysec",
        replicaof: str | None = None,
    ):
        self.port = port
        self.directory = directory
        self.dbfilename = dbfilename
        self.store = DataStore()
        self.aof = AOFManager(
            directory=directory,
            appendonly=appendonly,
            appenddirname=appenddirname,
            appendfilename=appendfilename,
            appendfsync=appendfsync,
        )
        if replicaof:
            parts = replicaof.strip().split()
            master_host, master_port = parts[0], int(parts[1])
            self.repl = ReplicationManager(role="slave", master_host=master_host, master_port=master_port)
        else:
            self.repl = ReplicationManager(role="master")

        self._next_client_id = 1
        self._id_lock = threading.Lock()
        self._running = True

        # Load RDB file if present
        for key, (val_bytes, expiry_ms) in load_rdb(self.directory, self.dbfilename).items():
            self.store.set_string(key, val_bytes, expiry_ms)

        # Replay AOF before initializing live append handle
        if self.aof.enabled:
            self.aof.replay(lambda cmd_args: self._execute_single(cmd_args, None, from_replay=True))
            self.aof.init_files()

    def _alloc_client_id(self) -> int:
        with self._id_lock:
            cid = self._next_client_id
            self._next_client_id += 1
            return cid

    def _config_value(self, key: str) -> str | None:
        kl = key.lower()
        mapping = {
            "dir": self.directory,
            "dbfilename": self.dbfilename,
            "appendonly": self.aof.appendonly,
            "appenddirname": self.aof.appenddirname,
            "appendfilename": self.aof.appendfilename,
            "appendfsync": self.aof.appendfsync,
        }
        return mapping.get(kl)

    def _execute_single(
        self,
        args: list[bytes],
        client: ClientState | None,
        from_replay: bool = False,
        from_master: bool = False,
    ) -> Any:
        if not args:
            return RespError("ERR empty command")
        cmd = args[0].decode("utf-8", errors="replace").upper()

        # ---------------- PING / ECHO ----------------
        if cmd == "PING":
            if client is not None and client.subscriptions:
                msg = args[1] if len(args) >= 2 else b""
                return [b"pong", msg]
            if len(args) >= 2:
                return args[1]
            return SimpleString("PONG")

        if cmd == "ECHO":
            if len(args) < 2:
                return RespError("ERR wrong number of arguments for 'echo' command")
            return args[1]

        # ---------------- CONFIG / KEYS / TYPE ----------------
        if cmd == "CONFIG":
            if len(args) >= 3 and args[1].decode("utf-8", errors="ignore").upper() == "GET":
                out: list[Any] = []
                for p in args[2:]:
                    pname = p.decode("utf-8", errors="replace")
                    val = self._config_value(pname)
                    if val is not None:
                        out.append(pname.lower())
                        out.append(val)
                return out
            return RespError("ERR unknown CONFIG subcommand")

        if cmd == "KEYS":
            pattern = args[1].decode("utf-8", errors="replace") if len(args) >= 2 else "*"
            return self.store.keys(pattern)

        if cmd == "TYPE":
            if len(args) < 2:
                return RespError("ERR wrong number of arguments for 'type' command")
            key = args[1].decode("utf-8", errors="replace")
            return SimpleString(self.store.key_type(key))

        # ---------------- STRINGS ----------------
        if cmd == "SET":
            if len(args) < 3:
                return RespError("ERR wrong number of arguments for 'set' command")
            key = args[1].decode("utf-8", errors="replace")
            val = args[2]
            expiry_ms: float | None = None
            i = 3
            while i < len(args):
                opt = args[i].decode("utf-8", errors="ignore").upper()
                if opt == "PX" and i + 1 < len(args):
                    expiry_ms = time.time() * 1000.0 + float(args[i + 1])
                    i += 2
                elif opt == "EX" and i + 1 < len(args):
                    expiry_ms = time.time() * 1000.0 + float(args[i + 1]) * 1000.0
                    i += 2
                else:
                    return RespError("ERR syntax error")
            self.store.set_string(key, val, expiry_ms)
            self._after_write(args, from_replay, from_master)
            return SimpleString("OK")

        if cmd == "GET":
            if len(args) < 2:
                return RespError("ERR wrong number of arguments for 'get' command")
            key = args[1].decode("utf-8", errors="replace")
            return self.store.get_string(key)

        if cmd == "DEL":
            if len(args) < 2:
                return RespError("ERR wrong number of arguments for 'del' command")
            keys = [a.decode("utf-8", errors="replace") for a in args[1:]]
            removed = self.store.delete(*keys)
            if removed:
                self._after_write(args, from_replay, from_master)
            return removed

        if cmd == "INCR":
            if len(args) < 2:
                return RespError("ERR wrong number of arguments for 'incr' command")
            key = args[1].decode("utf-8", errors="replace")
            try:
                val = self.store.incr(key)
            except ValueError as exc:
                return RespError(str(exc))
            self._after_write(args, from_replay, from_master)
            return val

        # ---------------- LISTS ----------------
        if cmd == "RPUSH":
            if len(args) < 3:
                return RespError("ERR wrong number of arguments for 'rpush' command")
            key = args[1].decode("utf-8", errors="replace")
            try:
                n = self.store.rpush(key, args[2:])
            except ValueError as exc:
                return RespError(str(exc))
            self._after_write(args, from_replay, from_master)
            return n

        if cmd == "LPUSH":
            if len(args) < 3:
                return RespError("ERR wrong number of arguments for 'lpush' command")
            key = args[1].decode("utf-8", errors="replace")
            try:
                n = self.store.lpush(key, args[2:])
            except ValueError as exc:
                return RespError(str(exc))
            self._after_write(args, from_replay, from_master)
            return n

        if cmd == "LRANGE":
            if len(args) < 4:
                return RespError("ERR wrong number of arguments for 'lrange' command")
            key = args[1].decode("utf-8", errors="replace")
            try:
                start = int(args[2])
                stop = int(args[3])
                return self.store.lrange(key, start, stop)
            except ValueError as exc:
                return RespError(str(exc))

        if cmd == "LLEN":
            if len(args) < 2:
                return RespError("ERR wrong number of arguments for 'llen' command")
            key = args[1].decode("utf-8", errors="replace")
            try:
                return self.store.llen(key)
            except ValueError as exc:
                return RespError(str(exc))

        if cmd == "LPOP":
            if len(args) < 2:
                return RespError("ERR wrong number of arguments for 'lpop' command")
            key = args[1].decode("utf-8", errors="replace")
            count = int(args[2]) if len(args) >= 3 else None
            try:
                res = self.store.lpop(key, count)
            except ValueError as exc:
                return RespError(str(exc))
            if res is not None:
                self._after_write(args, from_replay, from_master)
            return res

        if cmd == "BLPOP":
            if len(args) < 3:
                return RespError("ERR wrong number of arguments for 'blpop' command")
            keys = [a.decode("utf-8", errors="replace") for a in args[1:-1]]
            timeout = float(args[-1])
            popped = self.store.blpop(keys, timeout)
            if popped is None:
                return NULL_ARRAY
            key, val = popped
            self._after_write([b"LPOP", key.encode("utf-8")], from_replay, from_master)
            return [key.encode("utf-8"), val]

        # ---------------- STREAMS ----------------
        if cmd == "XADD":
            if len(args) < 5 or (len(args) - 3) % 2 != 0:
                return RespError("ERR wrong number of arguments for 'xadd' command")
            key = args[1].decode("utf-8", errors="replace")
            entry_id = args[2].decode("utf-8", errors="replace")
            fields = [(args[i], args[i + 1]) for i in range(3, len(args), 2)]
            try:
                final_id = self.store.xadd(key, entry_id, fields)
            except ValueError as exc:
                return RespError(str(exc))
            self._after_write(args, from_replay, from_master)
            return final_id.encode("ascii")

        if cmd == "XRANGE":
            if len(args) < 4:
                return RespError("ERR wrong number of arguments for 'xrange' command")
            key = args[1].decode("utf-8", errors="replace")
            start = args[2].decode("utf-8", errors="replace")
            end = args[3].decode("utf-8", errors="replace")
            try:
                return self.store.xrange(key, start, end)
            except ValueError as exc:
                return RespError(str(exc))

        if cmd == "XREAD":
            idx = 1
            block_ms: int | None = None
            if idx < len(args) and args[idx].decode("utf-8", errors="ignore").upper() == "BLOCK":
                block_ms = int(args[idx + 1])
                idx += 2
            if idx >= len(args) or args[idx].decode("utf-8", errors="ignore").upper() != "STREAMS":
                return RespError("ERR syntax error")
            idx += 1
            rest = args[idx:]
            if len(rest) == 0 or len(rest) % 2 != 0:
                return RespError("ERR Unbalanced XREAD list of streams")
            half = len(rest) // 2
            streams = [
                (rest[i].decode("utf-8", errors="replace"), rest[i + half].decode("utf-8", errors="replace"))
                for i in range(half)
            ]
            res = self.store.xread(streams, block_ms=block_ms)
            return res if res is not None else NULL_ARRAY

        # ---------------- SORTED SETS ----------------
        if cmd == "ZADD":
            if len(args) < 4 or (len(args) - 2) % 2 != 0:
                return RespError("ERR wrong number of arguments for 'zadd' command")
            key = args[1].decode("utf-8", errors="replace")
            pairs = []
            try:
                for i in range(2, len(args), 2):
                    score = float(args[i])
                    member = args[i + 1].decode("utf-8", errors="replace")
                    pairs.append((score, member))
                added = self.store.zadd(key, pairs)
            except ValueError as exc:
                return RespError(str(exc))
            self._after_write(args, from_replay, from_master)
            return added

        if cmd == "ZRANK":
            if len(args) < 3:
                return RespError("ERR wrong number of arguments for 'zrank' command")
            key = args[1].decode("utf-8", errors="replace")
            member = args[2].decode("utf-8", errors="replace")
            return self.store.zrank(key, member)

        if cmd == "ZRANGE":
            if len(args) < 4:
                return RespError("ERR wrong number of arguments for 'zrange' command")
            key = args[1].decode("utf-8", errors="replace")
            start = int(args[2])
            stop = int(args[3])
            return [m.encode("utf-8") for m in self.store.zrange(key, start, stop)]

        if cmd == "ZCARD":
            if len(args) < 2:
                return RespError("ERR wrong number of arguments for 'zcard' command")
            key = args[1].decode("utf-8", errors="replace")
            return self.store.zcard(key)

        if cmd == "ZSCORE":
            if len(args) < 3:
                return RespError("ERR wrong number of arguments for 'zscore' command")
            key = args[1].decode("utf-8", errors="replace")
            member = args[2].decode("utf-8", errors="replace")
            sc = self.store.zscore(key, member)
            return None if sc is None else _format_score(sc).encode("ascii")

        if cmd == "ZREM":
            if len(args) < 3:
                return RespError("ERR wrong number of arguments for 'zrem' command")
            key = args[1].decode("utf-8", errors="replace")
            members = [a.decode("utf-8", errors="replace") for a in args[2:]]
            removed = self.store.zrem(key, members)
            if removed:
                self._after_write(args, from_replay, from_master)
            return removed

        # ---------------- BITMAPS ----------------
        if cmd == "SETBIT":
            if len(args) < 4:
                return RespError("ERR wrong number of arguments for 'setbit' command")
            key = args[1].decode("utf-8", errors="replace")
            try:
                old = self.store.setbit(key, int(args[2]), int(args[3]))
            except ValueError as exc:
                return RespError(str(exc))
            self._after_write(args, from_replay, from_master)
            return old

        if cmd == "GETBIT":
            if len(args) < 3:
                return RespError("ERR wrong number of arguments for 'getbit' command")
            key = args[1].decode("utf-8", errors="replace")
            try:
                return self.store.getbit(key, int(args[2]))
            except ValueError as exc:
                return RespError(str(exc))

        if cmd == "BITCOUNT":
            if len(args) < 2:
                return RespError("ERR wrong number of arguments for 'bitcount' command")
            key = args[1].decode("utf-8", errors="replace")
            try:
                if len(args) >= 4:
                    mode = args[4].decode("utf-8", errors="ignore").upper() if len(args) >= 5 else "BYTE"
                    return self.store.bitcount(key, int(args[2]), int(args[3]), mode)
                return self.store.bitcount(key)
            except ValueError as exc:
                return RespError(str(exc))

        if cmd == "BITOP":
            if len(args) < 4:
                return RespError("ERR wrong number of arguments for 'bitop' command")
            op = args[1].decode("utf-8", errors="replace")
            dest = args[2].decode("utf-8", errors="replace")
            src_keys = [a.decode("utf-8", errors="replace") for a in args[3:]]
            try:
                n = self.store.bitop(op, dest, src_keys)
            except ValueError as exc:
                return RespError(str(exc))
            self._after_write(args, from_replay, from_master)
            return n

        # ---------------- GEOSPATIAL ----------------
        if cmd == "GEOADD":
            if len(args) < 5 or (len(args) - 2) % 3 != 0:
                return RespError("ERR wrong number of arguments for 'geoadd' command")
            key = args[1].decode("utf-8", errors="replace")
            pairs = []
            for i in range(2, len(args), 3):
                try:
                    lon = float(args[i])
                    lat = float(args[i + 1])
                except ValueError:
                    return RespError("ERR value is not a valid float")
                if not validate_coords(lon, lat):
                    return RespError(
                        f"ERR invalid longitude,latitude pair {args[i].decode()},{args[i+1].decode()}"
                    )
                member = args[i + 2].decode("utf-8", errors="replace")
                pairs.append((float(encode_geohash(lon, lat)), member))
            try:
                added = self.store.zadd(key, pairs)
            except ValueError as exc:
                return RespError(str(exc))
            self._after_write(args, from_replay, from_master)
            return added

        if cmd == "GEOPOS":
            if len(args) < 2:
                return RespError("ERR wrong number of arguments for 'geopos' command")
            key = args[1].decode("utf-8", errors="replace")
            out = []
            for m_b in args[2:]:
                member = m_b.decode("utf-8", errors="replace")
                sc = self.store.zscore(key, member)
                if sc is None:
                    out.append(NULL_ARRAY)
                else:
                    lon, lat = decode_geohash(int(sc))
                    out.append([repr(lon).encode("ascii"), repr(lat).encode("ascii")])
            return out

        if cmd == "GEODIST":
            if len(args) < 4:
                return RespError("ERR wrong number of arguments for 'geodist' command")
            key = args[1].decode("utf-8", errors="replace")
            m1 = args[2].decode("utf-8", errors="replace")
            m2 = args[3].decode("utf-8", errors="replace")
            unit = args[4].decode("utf-8", errors="replace") if len(args) >= 5 else "m"
            s1 = self.store.zscore(key, m1)
            s2 = self.store.zscore(key, m2)
            if s1 is None or s2 is None:
                return None
            lon1, lat1 = decode_geohash(int(s1))
            lon2, lat2 = decode_geohash(int(s2))
            try:
                d = convert_distance(distance_m(lon1, lat1, lon2, lat2), unit)
            except ValueError as exc:
                return RespError(f"ERR {exc}")
            return f"{d:.4f}".encode("ascii")

        if cmd == "GEOSEARCH":
            if len(args) < 7:
                return RespError("ERR wrong number of arguments for 'geosearch' command")
            key = args[1].decode("utf-8", errors="replace")
            idx = 2
            mode = args[idx].decode("utf-8", errors="ignore").upper()
            if mode == "FROMLONLAT":
                lon = float(args[idx + 1])
                lat = float(args[idx + 2])
                idx += 3
            elif mode == "FROMMEMBER":
                member = args[idx + 1].decode("utf-8", errors="replace")
                sc = self.store.zscore(key, member)
                if sc is None:
                    return []
                lon, lat = decode_geohash(int(sc))
                idx += 2
            else:
                return RespError("ERR syntax error")
            if args[idx].decode("utf-8", errors="ignore").upper() != "BYRADIUS":
                return RespError("ERR syntax error")
            radius = float(args[idx + 1])
            unit = args[idx + 2].decode("utf-8", errors="replace")
            try:
                # convert radius to meters
                from .geo import UNIT_FACTORS
                factor = UNIT_FACTORS.get(unit.lower())
                if factor is None:
                    raise ValueError("unsupported unit provided. please use M, KM, FT, MI")
                radius_m = radius * factor
            except ValueError as exc:
                return RespError(f"ERR {exc}")
            matches = []
            for member, sc in self.store.zall(key).items():
                mlon, mlat = decode_geohash(int(sc))
                if distance_m(lon, lat, mlon, mlat) <= radius_m:
                    matches.append(member.encode("utf-8"))
            return matches

        # ---------------- REPLICATION ----------------
        if cmd == "INFO":
            return self.repl.info_section()

        if cmd == "REPLCONF":
            return SimpleString("OK")

        if cmd == "WAIT":
            if len(args) < 3:
                return RespError("ERR wrong number of arguments for 'wait' command")
            return self.repl.wait(int(args[1]), int(args[2]))

        # ---------------- PUB/SUB ----------------
        if cmd == "PUBLISH":
            if len(args) < 3:
                return RespError("ERR wrong number of arguments for 'publish' command")
            channel = args[1].decode("utf-8", errors="replace")
            msg = args[2]
            payload = encode([b"message", channel.encode("utf-8"), msg])
            return self.store.publish(channel, payload)

        # ---------------- ACL ----------------
        if cmd == "ACL":
            if len(args) < 2:
                return RespError("ERR wrong number of arguments for 'acl' command")
            sub = args[1].decode("utf-8", errors="ignore").upper()
            if sub == "WHOAMI":
                uname = client.username if client else "default"
                return uname.encode("utf-8")
            if sub == "GETUSER" and len(args) >= 3:
                uname = args[2].decode("utf-8", errors="replace")
                user = self.store.acl_getuser(uname)
                if user is None:
                    return None
                flags = ["on"]
                if user.nopass:
                    flags.append("nopass")
                return [
                    "flags",
                    flags,
                    "passwords",
                    list(user.passwords),
                ]
            if sub == "SETUSER" and len(args) >= 3:
                uname = args[2].decode("utf-8", errors="replace")
                rules = [a.decode("utf-8", errors="replace") for a in args[3:]]
                self.store.acl_setuser(uname, rules)
                return SimpleString("OK")
            return RespError("ERR unknown ACL subcommand")

        return RespError(f"ERR unknown command '{cmd}'")

    def _after_write(self, args: list[bytes], from_replay: bool, from_master: bool) -> None:
        cmd = args[0].decode("ascii", errors="ignore").upper()
        if cmd not in PROPAGATED_COMMANDS:
            return
        if not from_replay:
            self.aof.append(args)
        if not from_master and not from_replay:
            self.repl.propagate(args)

    def _handle_client(self, conn: socket.socket) -> None:
        cid = self._alloc_client_id()
        client = ClientState(
            client_id=cid,
            sock=conn,
            authed=not self.store.default_requires_auth(),
            username="default",
        )
        reader = RespReader(conn)
        replica_conn = None
        try:
            while self._running:
                item = reader.read_command_with_raw()
                if item is None:
                    break
                args, _raw = item
                if not args:
                    continue
                cmd = args[0].decode("utf-8", errors="replace").upper()

                # If this connection was promoted to a replica, read ACKs only
                if replica_conn is not None:
                    if cmd == "REPLCONF" and len(args) >= 3 and args[1].decode("ascii", errors="ignore").upper() == "ACK":
                        self.repl.update_ack(replica_conn, int(args[2]))
                    continue

                if cmd == "QUIT":
                    client.send(encode(SimpleString("OK")))
                    break

                # AUTH command works even when unauthenticated
                if cmd == "AUTH":
                    if len(args) == 2:
                        uname = "default"
                        pw = args[1].decode("utf-8", errors="replace")
                    elif len(args) >= 3:
                        uname = args[1].decode("utf-8", errors="replace")
                        pw = args[2].decode("utf-8", errors="replace")
                    else:
                        client.send(encode(RespError("ERR wrong number of arguments for 'auth' command")))
                        continue
                    if self.store.acl_auth(uname, pw):
                        client.authed = True
                        client.username = uname
                        client.send(encode(SimpleString("OK")))
                    else:
                        client.send(encode(RespError("WRONGPASS invalid username-password pair or user is disabled.")))
                    continue

                if not client.authed:
                    client.send(encode(RespError("NOAUTH Authentication required.")))
                    continue

                # Subscribed mode handling
                if client.subscriptions:
                    if cmd == "SUBSCRIBE":
                        for ch_b in args[1:]:
                            ch = ch_b.decode("utf-8", errors="replace")
                            client.subscriptions.add(ch)
                            self.store.subscribe(client.client_id, client.send, ch)
                            client.send(encode([b"subscribe", ch.encode("utf-8"), len(client.subscriptions)]))
                        continue
                    if cmd == "UNSUBSCRIBE":
                        targets = (
                            [a.decode("utf-8", errors="replace") for a in args[1:]]
                            if len(args) >= 2
                            else list(client.subscriptions)
                        )
                        if not targets:
                            client.send(encode([b"unsubscribe", None, 0]))
                        for ch in targets:
                            client.subscriptions.discard(ch)
                            self.store.unsubscribe(client.client_id, ch)
                            client.send(encode([b"unsubscribe", ch.encode("utf-8"), len(client.subscriptions)]))
                        continue
                    if cmd == "PING":
                        msg = args[1] if len(args) >= 2 else b""
                        client.send(encode([b"pong", msg]))
                        continue
                    if cmd in ("RESET",):
                        for ch in list(client.subscriptions):
                            self.store.unsubscribe(client.client_id, ch)
                        client.subscriptions.clear()
                        client.send(encode(SimpleString("RESET")))
                        continue
                    client.send(
                        encode(
                            RespError(
                                f"ERR Can't execute '{cmd.lower()}': only (P|S)SUBSCRIBE / (P|S)UNSUBSCRIBE / PING / QUIT / RESET are allowed in this context"
                            )
                        )
                    )
                    continue

                if cmd == "SUBSCRIBE":
                    if len(args) < 2:
                        client.send(encode(RespError("ERR wrong number of arguments for 'subscribe' command")))
                        continue
                    for ch_b in args[1:]:
                        ch = ch_b.decode("utf-8", errors="replace")
                        client.subscriptions.add(ch)
                        self.store.subscribe(client.client_id, client.send, ch)
                        client.send(encode([b"subscribe", ch.encode("utf-8"), len(client.subscriptions)]))
                    continue

                if cmd == "UNSUBSCRIBE":
                    targets = [a.decode("utf-8", errors="replace") for a in args[1:]]
                    if not targets:
                        client.send(encode([b"unsubscribe", None, 0]))
                    for ch in targets:
                        client.subscriptions.discard(ch)
                        self.store.unsubscribe(client.client_id, ch)
                        client.send(encode([b"unsubscribe", ch.encode("utf-8"), len(client.subscriptions)]))
                    continue

                # Optimistic Locking: WATCH / UNWATCH
                if cmd == "WATCH":
                    if client.in_multi:
                        client.send(encode(RespError("ERR WATCH inside MULTI is not allowed")))
                        continue
                    if len(args) < 2:
                        client.send(encode(RespError("ERR wrong number of arguments for 'watch' command")))
                        continue
                    for k_b in args[1:]:
                        k = k_b.decode("utf-8", errors="replace")
                        client.watched[k] = self.store.version_of(k)
                    client.send(encode(SimpleString("OK")))
                    continue

                if cmd == "UNWATCH":
                    client.watched.clear()
                    client.send(encode(SimpleString("OK")))
                    continue

                # Transactions: MULTI / EXEC / DISCARD
                if cmd == "MULTI":
                    if client.in_multi:
                        client.send(encode(RespError("ERR MULTI calls can not be nested")))
                        continue
                    client.in_multi = True
                    client.tx_queue.clear()
                    client.send(encode(SimpleString("OK")))
                    continue

                if cmd == "DISCARD":
                    if not client.in_multi:
                        client.send(encode(RespError("ERR DISCARD without MULTI")))
                        continue
                    client.in_multi = False
                    client.tx_queue.clear()
                    client.watched.clear()
                    client.send(encode(SimpleString("OK")))
                    continue

                if cmd == "EXEC":
                    if not client.in_multi:
                        client.send(encode(RespError("ERR EXEC without MULTI")))
                        continue
                    queued = list(client.tx_queue)
                    watched = dict(client.watched)
                    client.in_multi = False
                    client.tx_queue.clear()
                    client.watched.clear()
                    with self.store.lock:
                        dirty = any(self.store.version_of(k) != v for k, v in watched.items())
                        if dirty:
                            client.send(encode(NULL_ARRAY))
                            continue
                        results = [self._execute_single(q, client) for q in queued]
                    client.send(encode(results))
                    continue

                if client.in_multi:
                    client.tx_queue.append(args)
                    client.send(encode(SimpleString("QUEUED")))
                    continue

                # Replication PSYNC promotion
                if cmd == "PSYNC":
                    header = f"+FULLRESYNC {self.repl.replid} {self.repl.master_repl_offset}\r\n".encode("ascii")
                    rdb_payload = f"${len(EMPTY_RDB_BYTES)}\r\n".encode("ascii") + EMPTY_RDB_BYTES
                    client.send(header + rdb_payload)
                    replica_conn = self.repl.add_replica(conn)
                    continue

                # Normal execution
                result = self._execute_single(args, client)
                client.send(encode(result))
        except (OSError, ValueError):
            pass
        finally:
            for ch in list(client.subscriptions):
                self.store.unsubscribe(client.client_id, ch)
            if replica_conn is not None:
                self.repl.remove_replica(replica_conn)
            try:
                conn.close()
            except OSError:
                pass

    def serve_forever(self) -> None:
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind(("127.0.0.1", self.port))
        srv.listen(128)

        if self.repl.role == "slave":
            threading.Thread(
                target=start_replica_loop,
                args=(self.repl, self.port, lambda args: self._execute_single(args, None, from_master=True)),
                daemon=True,
            ).start()

        def _shutdown(*_args):
            self._running = False
            try:
                srv.close()
            except OSError:
                pass

        signal.signal(signal.SIGTERM, _shutdown)
        signal.signal(signal.SIGINT, _shutdown)

        try:
            while self._running:
                try:
                    conn, _ = srv.accept()
                except OSError:
                    break
                conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                threading.Thread(target=self._handle_client, args=(conn,), daemon=True).start()
        finally:
            self.aof.close()
            try:
                srv.close()
            except OSError:
                pass


def main() -> None:
    parser = argparse.ArgumentParser(description="Build your own Redis")
    parser.add_argument("--port", type=int, default=6379)
    parser.add_argument("--dir", default=".")
    parser.add_argument("--dbfilename", default="dump.rdb")
    parser.add_argument("--appendonly", default="no")
    parser.add_argument("--appenddirname", default="appendonlydir")
    parser.add_argument("--appendfilename", default="appendonly.aof")
    parser.add_argument("--appendfsync", default="everysec")
    parser.add_argument("--replicaof", default=None)
    args = parser.parse_args()

    server = RedisServer(
        port=args.port,
        directory=args.dir,
        dbfilename=args.dbfilename,
        appendonly=args.appendonly,
        appenddirname=args.appenddirname,
        appendfilename=args.appendfilename,
        appendfsync=args.appendfsync,
        replicaof=args.replicaof,
    )
    server.serve_forever()


if __name__ == "__main__":
    main()
