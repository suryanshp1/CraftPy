"""Reference implementation of a stdlib-only LSM-Tree storage engine.

On-disk layout inside <db_dir>:
  manifest.json   Ordered list of immutable SSTable filenames (oldest -> newest)
                  plus monotonically increasing `next_id`.
  wal.log         Binary length-prefixed frames: [4B length BE][4B crc32 BE][JSON payload].
  sst_NNNNNN.db   Self-describing binary SSTable (magic LSM1, sorted records,
                  sparse index, double-hashed Bloom filter, 28B footer).
  metrics.json    Persisted lookup counters (`bloom_skips`, `sstable_reads`).
"""

from __future__ import annotations

import bisect
import hashlib
import heapq
import json
import math
import os
import struct
import sys
import zlib
from pathlib import Path
from typing import Iterator, Optional

# --------------------------------------------------------------------------- #
# Binary format constants
# --------------------------------------------------------------------------- #
WAL_FRAME_HEADER = struct.Struct(">II")  # (payload_len, crc32)

SST_MAGIC = b"LSM1"
SST_VERSION = 1
SST_HEADER = struct.Struct(">4sI")       # (magic, version)
SST_RECORD_HDR = struct.Struct(">IIB")   # (key_len, val_len, is_tombstone)
SST_INDEX_COUNT = struct.Struct(">I")    # (entry_count)
SST_INDEX_ENTRY = struct.Struct(">IQ")   # (key_len, byte_offset)
SST_BLOOM_HDR = struct.Struct(">III")    # (num_bits, num_hashes, bitset_len)
SST_FOOTER = struct.Struct(">QQQ4s")     # (index_offset, bloom_offset, record_count, magic)

SPARSE_INDEX_STRIDE = 4
BLOOM_FALSE_POSITIVE_RATE = 0.01

TOMBSTONE = object()


# --------------------------------------------------------------------------- #
# Atomic JSON helper
# --------------------------------------------------------------------------- #
def _atomic_write_json(path: Path, data: dict) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    encoded = (json.dumps(data, indent=2) + "\n").encode("utf-8")
    with open(tmp, "wb") as f:
        f.write(encoded)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


# --------------------------------------------------------------------------- #
# Bloom filter (blake2b double hashing)
# --------------------------------------------------------------------------- #
class BloomFilter:
    def __init__(self, num_bits: int, num_hashes: int, bitset: bytearray | bytes):
        self.num_bits = num_bits
        self.num_hashes = num_hashes
        self.bitset = bytearray(bitset)

    @classmethod
    def build(cls, keys: list[bytes], fp_rate: float = BLOOM_FALSE_POSITIVE_RATE) -> "BloomFilter":
        n = max(1, len(keys))
        raw_bits = -n * math.log(fp_rate) / (math.log(2) ** 2)
        num_bits = max(64, int(math.ceil(raw_bits / 8.0)) * 8)
        num_hashes = max(1, min(10, round((num_bits / n) * math.log(2))))
        bf = cls(num_bits, num_hashes, bytearray(num_bits // 8))
        for key in keys:
            bf.add(key)
        return bf

    @staticmethod
    def _hashes(key: bytes) -> tuple[int, int]:
        digest = hashlib.blake2b(key, digest_size=16).digest()
        h1, h2 = struct.unpack("<QQ", digest)
        return h1, (h2 | 1)

    def add(self, key: bytes) -> None:
        h1, h2 = self._hashes(key)
        m = self.num_bits
        for i in range(self.num_hashes):
            bit = (h1 + i * h2) % m
            self.bitset[bit >> 3] |= 1 << (bit & 7)

    def might_contain(self, key: bytes) -> bool:
        if self.num_bits <= 0 or not self.bitset:
            return False
        h1, h2 = self._hashes(key)
        m = self.num_bits
        for i in range(self.num_hashes):
            bit = (h1 + i * h2) % m
            if not (self.bitset[bit >> 3] & (1 << (bit & 7))):
                return False
        return True

    def to_bytes(self) -> bytes:
        return SST_BLOOM_HDR.pack(self.num_bits, self.num_hashes, len(self.bitset)) + bytes(self.bitset)

    @classmethod
    def from_bytes(cls, data: bytes) -> "BloomFilter":
        num_bits, num_hashes, bitset_len = SST_BLOOM_HDR.unpack_from(data, 0)
        bitset = data[SST_BLOOM_HDR.size : SST_BLOOM_HDR.size + bitset_len]
        return cls(num_bits, num_hashes, bitset)


# --------------------------------------------------------------------------- #
# SSTable writer & reader
# --------------------------------------------------------------------------- #
def write_sstable(path: Path, entries: list[tuple[bytes, bytes, bool]], stride: int = SPARSE_INDEX_STRIDE) -> None:
    """Write pre-sorted (key_bytes, val_bytes, is_tombstone) entries atomically."""
    tmp = path.with_suffix(path.suffix + ".tmp")
    sparse_index: list[tuple[bytes, int]] = []
    bloom_keys: list[bytes] = []

    with open(tmp, "wb") as f:
        f.write(SST_HEADER.pack(SST_MAGIC, SST_VERSION))

        for idx, (key_b, val_b, is_tomb) in enumerate(entries):
            offset = f.tell()
            if idx % stride == 0:
                sparse_index.append((key_b, offset))
            bloom_keys.append(key_b)
            payload_val = b"" if is_tomb else val_b
            f.write(SST_RECORD_HDR.pack(len(key_b), len(payload_val), 1 if is_tomb else 0))
            f.write(key_b)
            if payload_val:
                f.write(payload_val)

        index_offset = f.tell()
        f.write(SST_INDEX_COUNT.pack(len(sparse_index)))
        for key_b, offset in sparse_index:
            f.write(SST_INDEX_ENTRY.pack(len(key_b), offset))
            f.write(key_b)

        bloom_offset = f.tell()
        bf = BloomFilter.build(bloom_keys)
        f.write(bf.to_bytes())

        f.write(SST_FOOTER.pack(index_offset, bloom_offset, len(entries), SST_MAGIC))
        f.flush()
        os.fsync(f.fileno())

    os.replace(tmp, path)


class SSTableReader:
    def __init__(self, path: Path):
        self.path = path
        self.file_size = path.stat().st_size
        if self.file_size < SST_HEADER.size + SST_FOOTER.size:
            raise ValueError(f"Corrupt SSTable {path.name}: too small")

        with open(path, "rb") as f:
            magic, version = SST_HEADER.unpack(f.read(SST_HEADER.size))
            if magic != SST_MAGIC or version != SST_VERSION:
                raise ValueError(f"Corrupt SSTable {path.name}: bad header")

            f.seek(self.file_size - SST_FOOTER.size)
            index_offset, bloom_offset, record_count, footer_magic = SST_FOOTER.unpack(
                f.read(SST_FOOTER.size)
            )
            if footer_magic != SST_MAGIC:
                raise ValueError(f"Corrupt SSTable {path.name}: bad footer")

        self.index_offset = index_offset
        self.bloom_offset = bloom_offset
        self.record_count = record_count
        self._bloom: Optional[BloomFilter] = None
        self._sparse_keys: Optional[list[bytes]] = None
        self._sparse_offsets: Optional[list[int]] = None

    def load_bloom(self) -> BloomFilter:
        if self._bloom is None:
            bloom_len = (self.file_size - SST_FOOTER.size) - self.bloom_offset
            with open(self.path, "rb") as f:
                f.seek(self.bloom_offset)
                self._bloom = BloomFilter.from_bytes(f.read(bloom_len))
        return self._bloom

    def load_sparse_index(self) -> tuple[list[bytes], list[int]]:
        if self._sparse_keys is None or self._sparse_offsets is None:
            index_len = self.bloom_offset - self.index_offset
            with open(self.path, "rb") as f:
                f.seek(self.index_offset)
                raw = f.read(index_len)
            (count,) = SST_INDEX_COUNT.unpack_from(raw, 0)
            pos = SST_INDEX_COUNT.size
            keys: list[bytes] = []
            offsets: list[int] = []
            for _ in range(count):
                klen, off = SST_INDEX_ENTRY.unpack_from(raw, pos)
                pos += SST_INDEX_ENTRY.size
                keys.append(raw[pos : pos + klen])
                pos += klen
                offsets.append(off)
            self._sparse_keys = keys
            self._sparse_offsets = offsets
        return self._sparse_keys, self._sparse_offsets

    def index_entry_count(self) -> int:
        keys, _ = self.load_sparse_index()
        return len(keys)

    def _block_bounds(self, key_b: bytes) -> tuple[int, int]:
        """Return (start_offset, end_offset) covering the sparse-index block for key_b."""
        keys, offsets = self.load_sparse_index()
        if not keys:
            return SST_HEADER.size, self.index_offset
        pos = bisect.bisect_right(keys, key_b) - 1
        if pos < 0:
            pos = 0
        start = offsets[pos]
        end = offsets[pos + 1] if (pos + 1) < len(offsets) else self.index_offset
        return start, end

    def get_in_block(self, key_b: bytes) -> tuple[bool, bytes, bool]:
        """Search only the sparse-index block that can hold key_b.

        Returns (found, val_bytes, is_tombstone).
        """
        if self.record_count == 0:
            return False, b"", False
        start, end = self._block_bounds(key_b)
        with open(self.path, "rb") as f:
            f.seek(start)
            while f.tell() < end:
                hdr = f.read(SST_RECORD_HDR.size)
                if len(hdr) < SST_RECORD_HDR.size:
                    break
                klen, vlen, is_tomb = SST_RECORD_HDR.unpack(hdr)
                rk = f.read(klen)
                if rk == key_b:
                    rv = f.read(vlen) if vlen else b""
                    return True, rv, bool(is_tomb)
                if rk > key_b:
                    return False, b"", False
                if vlen:
                    f.seek(vlen, os.SEEK_CUR)
        return False, b"", False

    def iter_range(self, start_key: Optional[bytes] = None, end_key: Optional[bytes] = None) -> Iterator[tuple[bytes, bytes, bool]]:
        """Yield sorted (key_bytes, val_bytes, is_tombstone) within [start_key, end_key]."""
        if self.record_count == 0:
            return
        if start_key is not None:
            start_off, _ = self._block_bounds(start_key)
        else:
            start_off = SST_HEADER.size

        with open(self.path, "rb") as f:
            f.seek(start_off)
            while f.tell() < self.index_offset:
                hdr = f.read(SST_RECORD_HDR.size)
                if len(hdr) < SST_RECORD_HDR.size:
                    break
                klen, vlen, is_tomb = SST_RECORD_HDR.unpack(hdr)
                rk = f.read(klen)
                if end_key is not None and rk > end_key:
                    break
                rv = f.read(vlen) if vlen else b""
                if start_key is not None and rk < start_key:
                    continue
                yield rk, rv, bool(is_tomb)


# --------------------------------------------------------------------------- #
# WAL helpers
# --------------------------------------------------------------------------- #
def encode_wal_frame(record: dict) -> bytes:
    payload = json.dumps(record, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    crc = zlib.crc32(payload) & 0xFFFFFFFF
    return WAL_FRAME_HEADER.pack(len(payload), crc) + payload


# --------------------------------------------------------------------------- #
# LSM-Tree engine
# --------------------------------------------------------------------------- #
class LSMTree:
    def __init__(self, db_dir: Path):
        self.db_dir = db_dir
        self.db_dir.mkdir(parents=True, exist_ok=True)
        self.wal_path = self.db_dir / "wal.log"
        self.manifest_path = self.db_dir / "manifest.json"
        self.metrics_path = self.db_dir / "metrics.json"

        self.manifest: list[str] = []
        self.next_id: int = 1
        self.memtable: dict[bytes, bytes | object] = {}
        self.wal_corrupt_records: int = 0
        self.metrics: dict[str, int] = {"bloom_skips": 0, "sstable_reads": 0}
        self._metrics_dirty: bool = False

        self._load_manifest()
        self._load_metrics()
        self._replay_wal()

    def _load_manifest(self) -> None:
        if not self.manifest_path.exists():
            return
        data = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        self.manifest = list(data.get("sstables", []))
        self.next_id = int(data.get("next_id", len(self.manifest) + 1))

    def _save_manifest(self) -> None:
        _atomic_write_json(self.manifest_path, {"sstables": self.manifest, "next_id": self.next_id})

    def _load_metrics(self) -> None:
        if not self.metrics_path.exists():
            return
        try:
            data = json.loads(self.metrics_path.read_text(encoding="utf-8"))
            self.metrics["bloom_skips"] = int(data.get("bloom_skips", 0))
            self.metrics["sstable_reads"] = int(data.get("sstable_reads", 0))
        except (ValueError, OSError):
            pass

    def _save_metrics(self) -> None:
        if self._metrics_dirty:
            _atomic_write_json(self.metrics_path, self.metrics)
            self._metrics_dirty = False

    def _replay_wal(self) -> None:
        if not self.wal_path.exists():
            return
        data = self.wal_path.read_bytes()
        pos = 0
        total = len(data)
        while pos < total:
            if total - pos < WAL_FRAME_HEADER.size:
                self.wal_corrupt_records += 1
                break
            length, stored_crc = WAL_FRAME_HEADER.unpack_from(data, pos)
            if length == 0:
                self.wal_corrupt_records += 1
                pos += WAL_FRAME_HEADER.size
                continue
            payload_start = pos + WAL_FRAME_HEADER.size
            payload_end = payload_start + length
            if payload_end > total:
                self.wal_corrupt_records += 1
                break
            payload = data[payload_start:payload_end]
            pos = payload_end

            actual_crc = zlib.crc32(payload) & 0xFFFFFFFF
            if actual_crc != stored_crc:
                self.wal_corrupt_records += 1
                continue

            try:
                rec = json.loads(payload.decode("utf-8"))
                op = rec["op"]
                key_b = rec["key"].encode("utf-8")
                if op == "PUT":
                    self.memtable[key_b] = rec["value"].encode("utf-8")
                elif op == "DEL":
                    self.memtable[key_b] = TOMBSTONE
                else:
                    self.wal_corrupt_records += 1
            except (UnicodeDecodeError, json.JSONDecodeError, KeyError, TypeError, AttributeError):
                self.wal_corrupt_records += 1

    def _append_wal(self, record: dict) -> None:
        frame = encode_wal_frame(record)
        with open(self.wal_path, "ab") as f:
            f.write(frame)
            f.flush()
            os.fsync(f.fileno())

    def put(self, key: str, value: str) -> None:
        self._append_wal({"op": "PUT", "key": key, "value": value})
        self.memtable[key.encode("utf-8")] = value.encode("utf-8")

    def delete(self, key: str) -> None:
        self._append_wal({"op": "DEL", "key": key})
        self.memtable[key.encode("utf-8")] = TOMBSTONE

    def get(self, key: str) -> Optional[str]:
        key_b = key.encode("utf-8")
        if key_b in self.memtable:
            val = self.memtable[key_b]
            return None if val is TOMBSTONE else val.decode("utf-8")

        try:
            for name in reversed(self.manifest):
                reader = SSTableReader(self.db_dir / name)
                if not reader.load_bloom().might_contain(key_b):
                    self.metrics["bloom_skips"] += 1
                    self._metrics_dirty = True
                    continue
                self.metrics["sstable_reads"] += 1
                self._metrics_dirty = True
                found, val_b, is_tomb = reader.get_in_block(key_b)
                if found:
                    return None if is_tomb else val_b.decode("utf-8")
            return None
        finally:
            self._save_metrics()

    def _next_sstable_name(self) -> str:
        name = f"sst_{self.next_id:06d}.db"
        self.next_id += 1
        return name

    def flush(self) -> Optional[str]:
        if not self.memtable:
            return None
        entries: list[tuple[bytes, bytes, bool]] = []
        for key_b in sorted(self.memtable.keys()):
            val = self.memtable[key_b]
            if val is TOMBSTONE:
                entries.append((key_b, b"", True))
            else:
                entries.append((key_b, val, False))

        name = self._next_sstable_name()
        write_sstable(self.db_dir / name, entries)
        self.manifest.append(name)
        self._save_manifest()

        # Truncate WAL only after SSTable and manifest are durably persisted.
        with open(self.wal_path, "wb") as f:
            f.flush()
            os.fsync(f.fileno())
        self.memtable.clear()
        return name

    def _kway_merge(
        self,
        sources: list[Iterator[tuple[bytes, bytes, bool]]],
        drop_tombstones: bool,
    ) -> Iterator[tuple[bytes, bytes, bool]]:
        """Merge sorted iterators ordered from newest (index 0) to oldest."""
        heap: list[tuple[bytes, int, bool, bytes, Iterator[tuple[bytes, bytes, bool]]]] = []
        for priority, it in enumerate(sources):
            first = next(it, None)
            if first is not None:
                rk, rv, is_tomb = first
                heapq.heappush(heap, (rk, priority, is_tomb, rv, it))

        last_key: Optional[bytes] = None
        while heap:
            rk, priority, is_tomb, rv, it = heapq.heappop(heap)
            nxt = next(it, None)
            if nxt is not None:
                nk, nv, nt = nxt
                heapq.heappush(heap, (nk, priority, nt, nv, it))

            if rk == last_key:
                continue
            last_key = rk

            if drop_tombstones and is_tomb:
                continue
            yield rk, rv, is_tomb

    def scan(self, start: str, end: str) -> list[tuple[str, str]]:
        start_b = start.encode("utf-8")
        end_b = end.encode("utf-8")
        if start_b > end_b:
            return []

        def mem_iter() -> Iterator[tuple[bytes, bytes, bool]]:
            for key_b in sorted(self.memtable.keys()):
                if key_b < start_b:
                    continue
                if key_b > end_b:
                    break
                val = self.memtable[key_b]
                if val is TOMBSTONE:
                    yield key_b, b"", True
                else:
                    yield key_b, val, False

        sources: list[Iterator[tuple[bytes, bytes, bool]]] = [mem_iter()]
        for name in reversed(self.manifest):
            reader = SSTableReader(self.db_dir / name)
            sources.append(reader.iter_range(start_b, end_b))

        out: list[tuple[str, str]] = []
        for rk, rv, _ in self._kway_merge(sources, drop_tombstones=True):
            out.append((rk.decode("utf-8"), rv.decode("utf-8")))
        return out

    def compact(self) -> Optional[str]:
        if len(self.manifest) < 2:
            return None

        old_names = list(self.manifest)
        sources = [SSTableReader(self.db_dir / name).iter_range() for name in reversed(old_names)]
        merged = list(self._kway_merge(sources, drop_tombstones=True))

        new_name = self._next_sstable_name()
        write_sstable(self.db_dir / new_name, merged)
        self.manifest = [new_name]
        self._save_manifest()

        for name in old_names:
            try:
                (self.db_dir / name).unlink()
            except FileNotFoundError:
                pass
        return new_name

    def stats(self) -> dict[str, int]:
        keys_indexed = 0
        for name in self.manifest:
            reader = SSTableReader(self.db_dir / name)
            keys_indexed += reader.index_entry_count()
        return {
            "memtable_size": len(self.memtable),
            "sstable_count": len(self.manifest),
            "wal_corrupt_records": self.wal_corrupt_records,
            "bloom_skips": self.metrics["bloom_skips"],
            "sstable_reads": self.metrics["sstable_reads"],
            "keys_indexed": keys_indexed,
        }


# --------------------------------------------------------------------------- #
# CLI entry point
# --------------------------------------------------------------------------- #
def main(argv: list[str] | None = None) -> None:
    args = sys.argv[1:] if argv is None else argv
    if len(args) < 2:
        print("usage: python -m app.main <db_dir> <command> [args...]", file=sys.stderr)
        sys.exit(2)

    db_dir = Path(args[0])
    cmd = args[1]
    rest = args[2:]
    engine = LSMTree(db_dir)

    if cmd == "put":
        if len(rest) != 2:
            print("usage: put <key> <value>", file=sys.stderr)
            sys.exit(2)
        engine.put(rest[0], rest[1])
        print("OK")
    elif cmd == "get":
        if len(rest) != 1:
            print("usage: get <key>", file=sys.stderr)
            sys.exit(2)
        val = engine.get(rest[0])
        print("NOT_FOUND" if val is None else val)
    elif cmd == "delete":
        if len(rest) != 1:
            print("usage: delete <key>", file=sys.stderr)
            sys.exit(2)
        engine.delete(rest[0])
        print("OK")
    elif cmd == "flush":
        name = engine.flush()
        print("EMPTY" if name is None else name)
    elif cmd == "scan":
        if len(rest) != 2:
            print("usage: scan <start> <end>", file=sys.stderr)
            sys.exit(2)
        for k, v in engine.scan(rest[0], rest[1]):
            print(f"{k}={v}")
    elif cmd == "compact":
        name = engine.compact()
        print("NOOP" if name is None else name)
    elif cmd == "stats":
        print(json.dumps(engine.stats()))
    else:
        print(f"unknown command: {cmd}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
