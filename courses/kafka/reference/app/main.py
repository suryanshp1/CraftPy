"""Reference solution for Build your own Kafka (all 25 stages).

Implements the Kafka binary wire protocol using Python's standard library only:
  - ApiVersions (key 18, v0..v4)
  - DescribeTopicPartitions (key 75, v0)
  - Fetch (key 1, v16)
  - Produce (key 0, v11)
  - KRaft __cluster_metadata-0 RecordBatch v2 parsing
  - Partition log reading and locked disk appends
  - Concurrent clients with serial requests per connection
"""

from __future__ import annotations

import argparse
import os
import socket
import struct
import threading
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

HOST = "127.0.0.1"
PORT = 9092

# API keys
API_PRODUCE = 0
API_FETCH = 1
API_API_VERSIONS = 18
API_DESCRIBE_TOPIC_PARTITIONS = 75

# Error codes
ERR_NONE = 0
ERR_UNKNOWN_TOPIC_OR_PARTITION = 3
ERR_UNSUPPORTED_VERSION = 35
ERR_UNKNOWN_TOPIC_ID = 100

ZERO_UUID = b"\x00" * 16
DEFAULT_TOPIC_AUTH_OPS = 0x00000DF8

# Supported API version ranges: (api_key, min_version, max_version)
SUPPORTED_APIS = [
    (API_PRODUCE, 0, 11),
    (API_FETCH, 0, 16),
    (API_API_VERSIONS, 0, 4),
    (API_DESCRIBE_TOPIC_PARTITIONS, 0, 0),
]

_LOG_LOCK = threading.Lock()


# --------------------------------------------------------------------------- #
# Binary buffer reader / writer helpers
# --------------------------------------------------------------------------- #
class BufferReader:
    def __init__(self, data: bytes, pos: int = 0):
        self.data = data
        self.pos = pos

    def remaining(self) -> int:
        return len(self.data) - self.pos

    def read_bytes(self, n: int) -> bytes:
        if n < 0 or self.pos + n > len(self.data):
            raise ValueError(f"Buffer underflow: need {n} bytes at {self.pos}, len={len(self.data)}")
        out = self.data[self.pos : self.pos + n]
        self.pos += n
        return out

    def read_i8(self) -> int:
        return struct.unpack(">b", self.read_bytes(1))[0]

    def read_u8(self) -> int:
        return struct.unpack(">B", self.read_bytes(1))[0]

    def read_i16(self) -> int:
        return struct.unpack(">h", self.read_bytes(2))[0]

    def read_i32(self) -> int:
        return struct.unpack(">i", self.read_bytes(4))[0]

    def read_u32(self) -> int:
        return struct.unpack(">I", self.read_bytes(4))[0]

    def read_i64(self) -> int:
        return struct.unpack(">q", self.read_bytes(8))[0]

    def read_uuid(self) -> bytes:
        return self.read_bytes(16)

    def read_uvarint(self) -> int:
        value = 0
        shift = 0
        while True:
            b = self.read_u8()
            value |= (b & 0x7F) << shift
            if (b & 0x80) == 0:
                return value
            shift += 7
            if shift > 70:
                raise ValueError("Unsigned varint too long")

    def read_varint(self) -> int:
        u = self.read_uvarint()
        return (u >> 1) ^ -(u & 1)

    def read_nullable_string(self) -> Optional[str]:
        length = self.read_i16()
        if length < 0:
            return None
        return self.read_bytes(length).decode("utf-8")

    def read_compact_string(self) -> Optional[str]:
        length = self.read_uvarint()
        if length == 0:
            return None
        return self.read_bytes(length - 1).decode("utf-8")

    def read_compact_bytes(self) -> Optional[bytes]:
        length = self.read_uvarint()
        if length == 0:
            return None
        return self.read_bytes(length - 1)

    def read_compact_array_len(self) -> int:
        """Return item count, or -1 for null array."""
        return self.read_uvarint() - 1

    def skip_tag_buffer(self) -> None:
        count = self.read_uvarint()
        for _ in range(count):
            _tag = self.read_uvarint()
            size = self.read_uvarint()
            self.read_bytes(size)


def encode_uvarint(value: int) -> bytes:
    if value < 0:
        raise ValueError(f"uvarint cannot be negative: {value}")
    out = bytearray()
    while True:
        byte = value & 0x7F
        value >>= 7
        if value:
            out.append(byte | 0x80)
        else:
            out.append(byte)
            break
    return bytes(out)


def encode_compact_string(value: Optional[str]) -> bytes:
    if value is None:
        return b"\x00"
    raw = value.encode("utf-8")
    return encode_uvarint(len(raw) + 1) + raw


def encode_compact_bytes(value: Optional[bytes]) -> bytes:
    if value is None:
        return b"\x00"
    return encode_uvarint(len(value) + 1) + value


def encode_compact_array_len(length: int) -> bytes:
    return encode_uvarint(length + 1)


def encode_compact_i32_array(values: List[int]) -> bytes:
    out = bytearray(encode_compact_array_len(len(values)))
    for v in values:
        out.extend(struct.pack(">i", v))
    return bytes(out)


# --------------------------------------------------------------------------- #
# KRaft cluster metadata parser (__cluster_metadata-0)
# --------------------------------------------------------------------------- #
@dataclass
class PartitionMeta:
    partition_id: int
    topic_id: bytes
    replicas: List[int]
    isr: List[int]
    leader_id: int
    leader_epoch: int


@dataclass
class TopicMeta:
    name: str
    topic_id: bytes
    partitions: Dict[int, PartitionMeta] = field(default_factory=dict)


@dataclass
class ClusterMetadata:
    topics_by_name: Dict[str, TopicMeta] = field(default_factory=dict)
    topics_by_id: Dict[bytes, TopicMeta] = field(default_factory=dict)


def parse_cluster_metadata(log_dir: Optional[str]) -> ClusterMetadata:
    meta = ClusterMetadata()
    if not log_dir:
        return meta
    path = os.path.join(log_dir, "__cluster_metadata-0", "00000000000000000000.log")
    if not os.path.isfile(path):
        return meta

    with open(path, "rb") as f:
        data = f.read()

    pos = 0
    while pos + 12 <= len(data):
        # RecordBatch v2 header starts with baseOffset (8) + batchLength (4)
        _base_offset, batch_length = struct.unpack_from(">qi", data, pos)
        if batch_length <= 0 or pos + 12 + batch_length > len(data):
            break
        batch_end = pos + 12 + batch_length
        # Fixed header after batchLength:
        # leaderEpoch(4) + magic(1) + crc(4) + attributes(2) + lastOffsetDelta(4) +
        # baseTimestamp(8) + maxTimestamp(8) + producerId(8) + producerEpoch(2) +
        # baseSequence(4) + recordsCount(4) = 49 bytes
        if batch_length < 49:
            break
        records_count = struct.unpack_from(">i", data, pos + 12 + 45)[0]
        r = BufferReader(data, pos + 12 + 49)

        for _ in range(records_count):
            if r.pos >= batch_end:
                break
            rec_len = r.read_varint()
            rec_end = r.pos + rec_len
            _attributes = r.read_i8()
            _ts_delta = r.read_varint()
            _offset_delta = r.read_varint()
            key_len = r.read_varint()
            if key_len > 0:
                r.read_bytes(key_len)
            val_len = r.read_varint()
            if val_len > 0:
                val = r.read_bytes(val_len)
                _parse_metadata_record_value(val, meta)
            r.pos = min(rec_end, batch_end)

        pos = batch_end

    return meta


def _parse_metadata_record_value(val: bytes, meta: ClusterMetadata) -> None:
    if len(val) < 3:
        return
    r = BufferReader(val)
    _frame_version = r.read_i8()
    record_type = r.read_i8()
    version = r.read_i8()

    if record_type == 2:  # TopicRecord
        name = r.read_compact_string()
        topic_id = r.read_uuid()
        if name is not None:
            topic = TopicMeta(name=name, topic_id=topic_id)
            meta.topics_by_name[name] = topic
            meta.topics_by_id[topic_id] = topic
    elif record_type == 3:  # PartitionRecord
        partition_id = r.read_i32()
        topic_id = r.read_uuid()
        rep_len = r.read_compact_array_len()
        replicas = [r.read_i32() for _ in range(max(rep_len, 0))]
        isr_len = r.read_compact_array_len()
        isr = [r.read_i32() for _ in range(max(isr_len, 0))]
        rem_len = r.read_compact_array_len()
        for _ in range(max(rem_len, 0)):
            r.read_i32()
        add_len = r.read_compact_array_len()
        for _ in range(max(add_len, 0)):
            r.read_i32()
        leader_id = r.read_i32()
        leader_epoch = r.read_i32()
        _partition_epoch = r.read_i32()
        if version >= 1 and r.remaining() > 0:
            dir_len = r.read_compact_array_len()
            for _ in range(max(dir_len, 0)):
                r.read_uuid()
        topic = meta.topics_by_id.get(topic_id)
        if topic is not None:
            topic.partitions[partition_id] = PartitionMeta(
                partition_id=partition_id,
                topic_id=topic_id,
                replicas=replicas,
                isr=isr,
                leader_id=leader_id,
                leader_epoch=leader_epoch,
            )


# --------------------------------------------------------------------------- #
# Partition log file helpers
# --------------------------------------------------------------------------- #
def partition_log_path(log_dir: str, topic_name: str, partition_index: int) -> str:
    return os.path.join(log_dir, f"{topic_name}-{partition_index}", "00000000000000000000.log")


def read_partition_log(log_dir: Optional[str], topic_name: str, partition_index: int) -> bytes:
    if not log_dir:
        return b""
    path = partition_log_path(log_dir, topic_name, partition_index)
    if not os.path.isfile(path):
        return b""
    with _LOG_LOCK:
        with open(path, "rb") as f:
            return f.read()


def append_partition_log(log_dir: Optional[str], topic_name: str, partition_index: int, records: bytes) -> None:
    if not log_dir or not records:
        return
    path = partition_log_path(log_dir, topic_name, partition_index)
    with _LOG_LOCK:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "ab") as f:
            f.write(records)


# --------------------------------------------------------------------------- #
# Response builders
# --------------------------------------------------------------------------- #
def frame_response(body: bytes) -> bytes:
    return struct.pack(">i", len(body)) + body


def handle_api_versions(correlation_id: int, api_version: int) -> bytes:
    # Response header v0: correlation_id only (no tag buffer)
    error_code = ERR_NONE if 0 <= api_version <= 4 else ERR_UNSUPPORTED_VERSION
    out = bytearray()
    out.extend(struct.pack(">ih", correlation_id, error_code))
    out.extend(encode_compact_array_len(len(SUPPORTED_APIS)))
    for key, min_v, max_v in SUPPORTED_APIS:
        out.extend(struct.pack(">hhh", key, min_v, max_v))
        out.append(0)  # TAG_BUFFER
    out.extend(struct.pack(">i", 0))  # throttle_time_ms
    out.append(0)  # TAG_BUFFER
    return frame_response(bytes(out))


def handle_describe_topic_partitions(
    correlation_id: int, reader: BufferReader, log_dir: Optional[str]
) -> bytes:
    meta = parse_cluster_metadata(log_dir)
    topic_count = reader.read_compact_array_len()
    requested: List[str] = []
    for _ in range(max(topic_count, 0)):
        name = reader.read_compact_string()
        reader.skip_tag_buffer()
        if name is not None:
            requested.append(name)

    # Sort topics alphabetically just like real Kafka
    requested.sort()

    out = bytearray()
    # Response header v1: correlation_id + TAG_BUFFER
    out.extend(struct.pack(">i", correlation_id))
    out.append(0)
    # throttle_time_ms
    out.extend(struct.pack(">i", 0))
    # topics COMPACT_ARRAY
    out.extend(encode_compact_array_len(len(requested)))

    for name in requested:
        topic = meta.topics_by_name.get(name)
        if topic is None:
            out.extend(struct.pack(">h", ERR_UNKNOWN_TOPIC_OR_PARTITION))
            out.extend(encode_compact_string(name))
            out.extend(ZERO_UUID)
            out.append(0)  # is_internal = False
            out.extend(encode_compact_array_len(0))  # empty partitions
            out.extend(struct.pack(">i", DEFAULT_TOPIC_AUTH_OPS))
            out.append(0)  # TAG_BUFFER
        else:
            out.extend(struct.pack(">h", ERR_NONE))
            out.extend(encode_compact_string(topic.name))
            out.extend(topic.topic_id)
            out.append(0)  # is_internal = False
            parts = [topic.partitions[idx] for idx in sorted(topic.partitions)]
            out.extend(encode_compact_array_len(len(parts)))
            for p in parts:
                out.extend(struct.pack(">hiii", ERR_NONE, p.partition_id, p.leader_id, p.leader_epoch))
                out.extend(encode_compact_i32_array(p.replicas))
                out.extend(encode_compact_i32_array(p.isr))
                out.extend(encode_compact_array_len(0))  # eligible_leader_replicas
                out.extend(encode_compact_array_len(0))  # last_known_elr
                out.extend(encode_compact_array_len(0))  # offline_replicas
                out.append(0)  # TAG_BUFFER
            out.extend(struct.pack(">i", DEFAULT_TOPIC_AUTH_OPS))
            out.append(0)  # TAG_BUFFER

    out.extend(struct.pack(">b", -1))  # next_cursor = null
    out.append(0)  # TAG_BUFFER
    return frame_response(bytes(out))


def handle_fetch(correlation_id: int, reader: BufferReader, log_dir: Optional[str]) -> bytes:
    meta = parse_cluster_metadata(log_dir)

    _max_wait_ms = reader.read_i32()
    _min_bytes = reader.read_i32()
    _max_bytes = reader.read_i32()
    _isolation_level = reader.read_i8()
    _session_id = reader.read_i32()
    _session_epoch = reader.read_i32()

    topic_count = reader.read_compact_array_len()
    topics_req: List[Tuple[bytes, List[int]]] = []
    for _ in range(max(topic_count, 0)):
        topic_id = reader.read_uuid()
        part_count = reader.read_compact_array_len()
        partitions: List[int] = []
        for _ in range(max(part_count, 0)):
            part_index = reader.read_i32()
            _cur_leader_epoch = reader.read_i32()
            _fetch_offset = reader.read_i64()
            _last_fetched_epoch = reader.read_i32()
            _log_start_offset = reader.read_i64()
            _partition_max_bytes = reader.read_i32()
            reader.skip_tag_buffer()
            partitions.append(part_index)
        reader.skip_tag_buffer()
        topics_req.append((topic_id, partitions))

    out = bytearray()
    # Response header v1
    out.extend(struct.pack(">i", correlation_id))
    out.append(0)
    # throttle_time_ms, error_code, session_id
    out.extend(struct.pack(">ihi", 0, ERR_NONE, 0))
    # responses COMPACT_ARRAY
    out.extend(encode_compact_array_len(len(topics_req)))

    for topic_id, partitions in topics_req:
        out.extend(topic_id)
        out.extend(encode_compact_array_len(len(partitions)))
        topic = meta.topics_by_id.get(topic_id)
        for part_index in partitions:
            if topic is None:
                err = ERR_UNKNOWN_TOPIC_ID
                records = b""
            elif part_index not in topic.partitions:
                err = ERR_UNKNOWN_TOPIC_OR_PARTITION
                records = b""
            else:
                err = ERR_NONE
                records = read_partition_log(log_dir, topic.name, part_index)

            out.extend(struct.pack(">ihqqq", part_index, err, 0, 0, 0))
            out.extend(encode_compact_array_len(0))  # aborted_transactions
            out.extend(struct.pack(">i", -1))  # preferred_read_replica
            out.extend(encode_compact_bytes(records))
            out.append(0)  # TAG_BUFFER
        out.append(0)  # TAG_BUFFER

    out.append(0)  # TAG_BUFFER
    return frame_response(bytes(out))


def handle_produce(correlation_id: int, reader: BufferReader, log_dir: Optional[str]) -> bytes:
    meta = parse_cluster_metadata(log_dir)

    _transactional_id = reader.read_compact_string()
    _acks = reader.read_i16()
    _timeout_ms = reader.read_i32()

    topic_count = reader.read_compact_array_len()
    topics_req: List[Tuple[str, List[Tuple[int, bytes]]]] = []
    for _ in range(max(topic_count, 0)):
        topic_name = reader.read_compact_string() or ""
        part_count = reader.read_compact_array_len()
        partitions: List[Tuple[int, bytes]] = []
        for _ in range(max(part_count, 0)):
            part_index = reader.read_i32()
            records = reader.read_compact_bytes() or b""
            reader.skip_tag_buffer()
            partitions.append((part_index, records))
        reader.skip_tag_buffer()
        topics_req.append((topic_name, partitions))

    out = bytearray()
    # Response header v1
    out.extend(struct.pack(">i", correlation_id))
    out.append(0)
    # responses COMPACT_ARRAY
    out.extend(encode_compact_array_len(len(topics_req)))

    for topic_name, partitions in topics_req:
        out.extend(encode_compact_string(topic_name))
        out.extend(encode_compact_array_len(len(partitions)))
        topic = meta.topics_by_name.get(topic_name)
        for part_index, records in partitions:
            valid = topic is not None and part_index in topic.partitions
            if valid:
                append_partition_log(log_dir, topic_name, part_index, records)
                err = ERR_NONE
                base_offset = 0
                log_start_offset = 0
            else:
                err = ERR_UNKNOWN_TOPIC_OR_PARTITION
                base_offset = -1
                log_start_offset = -1

            out.extend(struct.pack(">ihqqq", part_index, err, base_offset, -1, log_start_offset))
            out.extend(encode_compact_array_len(0))  # record_errors
            out.extend(encode_compact_string(None))  # error_message = null
            out.append(0)  # TAG_BUFFER
        out.append(0)  # TAG_BUFFER

    out.extend(struct.pack(">i", 0))  # throttle_time_ms
    out.append(0)  # TAG_BUFFER
    return frame_response(bytes(out))


# --------------------------------------------------------------------------- #
# Network loop & config loading
# --------------------------------------------------------------------------- #
def recv_exact(conn: socket.socket, n: int) -> Optional[bytes]:
    buf = bytearray()
    while len(buf) < n:
        chunk = conn.recv(n - len(buf))
        if not chunk:
            return None
        buf.extend(chunk)
    return bytes(buf)


def handle_client(conn: socket.socket, log_dir: Optional[str]) -> None:
    with conn:
        while True:
            size_bytes = recv_exact(conn, 4)
            if size_bytes is None:
                return
            (msg_size,) = struct.unpack(">i", size_bytes)
            if msg_size < 8:
                return
            payload = recv_exact(conn, msg_size)
            if payload is None:
                return

            reader = BufferReader(payload)
            api_key = reader.read_i16()
            api_version = reader.read_i16()
            correlation_id = reader.read_i32()

            # Request header v2: nullable client_id + TAG_BUFFER
            if reader.remaining() >= 2:
                _client_id = reader.read_nullable_string()
                if reader.remaining() >= 1:
                    reader.skip_tag_buffer()

            if api_key == API_API_VERSIONS:
                resp = handle_api_versions(correlation_id, api_version)
            elif api_key == API_DESCRIBE_TOPIC_PARTITIONS:
                resp = handle_describe_topic_partitions(correlation_id, reader, log_dir)
            elif api_key == API_FETCH:
                resp = handle_fetch(correlation_id, reader, log_dir)
            elif api_key == API_PRODUCE:
                resp = handle_produce(correlation_id, reader, log_dir)
            else:
                resp = handle_api_versions(correlation_id, -1)

            conn.sendall(resp)


def parse_server_properties(path: str) -> Optional[str]:
    if not os.path.isfile(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            if key.strip() == "log.dirs":
                first_dir = val.strip().split(",")[0].strip()
                if first_dir:
                    return first_dir
    return None


def resolve_log_dir(properties_path: Optional[str], log_dir_arg: Optional[str]) -> Optional[str]:
    if log_dir_arg:
        return log_dir_arg
    if properties_path:
        return parse_server_properties(properties_path)
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Build your own Kafka broker")
    parser.add_argument("properties", nargs="?", help="Path to server.properties")
    parser.add_argument("--log-dir", dest="log_dir", help="KRaft log directory override")
    args = parser.parse_args()

    log_dir = resolve_log_dir(args.properties, args.log_dir)
    server = socket.create_server((HOST, PORT))
    while True:
        conn, _ = server.accept()
        threading.Thread(target=handle_client, args=(conn, log_dir), daemon=True).start()


if __name__ == "__main__":
    main()
