"""Kafka wire-protocol & KRaft log helpers shared by all Kafka stage tests."""

from __future__ import annotations

import os
import socket
import struct
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from harness import fail, recv_exact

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


# --------------------------------------------------------------------------- #
# Pure-Python CRC32C (Castagnoli) for authentic RecordBatch v2 checksums
# --------------------------------------------------------------------------- #
def _build_crc32c_table() -> List[int]:
    poly = 0x82F63B78
    table = []
    for i in range(256):
        crc = i
        for _ in range(8):
            if crc & 1:
                crc = (crc >> 1) ^ poly
            else:
                crc >>= 1
        table.append(crc)
    return table


_CRC32C_TABLE = _build_crc32c_table()


def crc32c(data: bytes) -> int:
    crc = 0xFFFFFFFF
    table = _CRC32C_TABLE
    for b in data:
        crc = table[(crc ^ b) & 0xFF] ^ (crc >> 8)
    return crc ^ 0xFFFFFFFF


# --------------------------------------------------------------------------- #
# Primitive encoding / decoding
# --------------------------------------------------------------------------- #
def encode_uvarint(value: int) -> bytes:
    out = bytearray()
    while True:
        b = value & 0x7F
        value >>= 7
        if value:
            out.append(b | 0x80)
        else:
            out.append(b)
            break
    return bytes(out)


def encode_varint(value: int) -> bytes:
    zigzag = (value << 1) ^ (-1 if value < 0 else 0)
    return encode_uvarint(zigzag)


def encode_nullable_string(value: Optional[str]) -> bytes:
    if value is None:
        return struct.pack(">h", -1)
    raw = value.encode("utf-8")
    return struct.pack(">h", len(raw)) + raw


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


def encode_compact_uuid_array(values: List[bytes]) -> bytes:
    out = bytearray(encode_compact_array_len(len(values)))
    for v in values:
        out.extend(v)
    return bytes(out)


class Reader:
    def __init__(self, data: bytes, pos: int = 0, logs=None):
        self.data = data
        self.pos = pos
        self.logs = logs

    def _msg_logs(self) -> Optional[str]:
        return self.logs() if callable(self.logs) else self.logs

    def remaining(self) -> int:
        return len(self.data) - self.pos

    def read_bytes(self, n: int, what: str = "bytes") -> bytes:
        if n < 0 or self.pos + n > len(self.data):
            fail(
                f"Response truncated while reading {what}: needed {n} bytes at offset {self.pos}, "
                f"but frame only has {len(self.data)} bytes.",
                self._msg_logs(),
            )
        out = self.data[self.pos : self.pos + n]
        self.pos += n
        return out

    def read_i8(self, what: str = "int8") -> int:
        return struct.unpack(">b", self.read_bytes(1, what))[0]

    def read_u8(self, what: str = "uint8") -> int:
        return struct.unpack(">B", self.read_bytes(1, what))[0]

    def read_i16(self, what: str = "int16") -> int:
        return struct.unpack(">h", self.read_bytes(2, what))[0]

    def read_i32(self, what: str = "int32") -> int:
        return struct.unpack(">i", self.read_bytes(4, what))[0]

    def read_u32(self, what: str = "uint32") -> int:
        return struct.unpack(">I", self.read_bytes(4, what))[0]

    def read_i64(self, what: str = "int64") -> int:
        return struct.unpack(">q", self.read_bytes(8, what))[0]

    def read_uuid(self, what: str = "uuid") -> bytes:
        return self.read_bytes(16, what)

    def read_uvarint(self, what: str = "uvarint") -> int:
        val = 0
        shift = 0
        while True:
            b = self.read_u8(what)
            val |= (b & 0x7F) << shift
            if not (b & 0x80):
                return val
            shift += 7
            if shift > 70:
                fail(f"Invalid {what}: varint exceeded 10 bytes.", self._msg_logs())

    def read_varint(self, what: str = "varint") -> int:
        u = self.read_uvarint(what)
        return (u >> 1) ^ -(u & 1)

    def read_compact_string(self, what: str = "compact_string") -> Optional[str]:
        length = self.read_uvarint(what)
        if length == 0:
            return None
        return self.read_bytes(length - 1, what).decode("utf-8", errors="replace")

    def read_compact_bytes(self, what: str = "compact_bytes") -> Optional[bytes]:
        length = self.read_uvarint(what)
        if length == 0:
            return None
        return self.read_bytes(length - 1, what)

    def read_compact_array_len(self, what: str = "compact_array") -> int:
        return self.read_uvarint(what) - 1

    def skip_tag_buffer(self, what: str = "tag_buffer") -> None:
        count = self.read_uvarint(what)
        for _ in range(count):
            self.read_uvarint(f"{what}.tag")
            size = self.read_uvarint(f"{what}.size")
            self.read_bytes(size, f"{what}.data")


# --------------------------------------------------------------------------- #
# RecordBatch v2 builder and parser
# --------------------------------------------------------------------------- #
def encode_record(
    value: Optional[bytes],
    key: Optional[bytes] = None,
    offset_delta: int = 0,
    timestamp_delta: int = 0,
    headers: Optional[List[Tuple[str, bytes]]] = None,
) -> bytes:
    body = bytearray()
    body.extend(struct.pack(">b", 0))  # attributes
    body.extend(encode_varint(timestamp_delta))
    body.extend(encode_varint(offset_delta))
    if key is None:
        body.extend(encode_varint(-1))
    else:
        body.extend(encode_varint(len(key)))
        body.extend(key)
    if value is None:
        body.extend(encode_varint(-1))
    else:
        body.extend(encode_varint(len(value)))
        body.extend(value)
    hdrs = headers or []
    body.extend(encode_uvarint(len(hdrs)))
    for hk, hv in hdrs:
        hk_b = hk.encode("utf-8")
        body.extend(encode_varint(len(hk_b)))
        body.extend(hk_b)
        body.extend(encode_varint(len(hv)))
        body.extend(hv)
    return encode_varint(len(body)) + bytes(body)


def encode_record_batch(
    records: List[bytes],
    base_offset: int = 0,
    partition_leader_epoch: int = 0,
    base_timestamp: int = 1710000000000,
) -> bytes:
    records_blob = b"".join(records)
    last_offset_delta = max(len(records) - 1, 0)
    crc_region = bytearray()
    crc_region.extend(struct.pack(">h", 0))  # attributes
    crc_region.extend(struct.pack(">i", last_offset_delta))
    crc_region.extend(struct.pack(">q", base_timestamp))
    crc_region.extend(struct.pack(">q", base_timestamp))
    crc_region.extend(struct.pack(">q", -1))  # producerId
    crc_region.extend(struct.pack(">h", -1))  # producerEpoch
    crc_region.extend(struct.pack(">i", -1))  # baseSequence
    crc_region.extend(struct.pack(">i", len(records)))
    crc_region.extend(records_blob)

    checksum = crc32c(bytes(crc_region))
    after_len = bytearray()
    after_len.extend(struct.pack(">i", partition_leader_epoch))
    after_len.extend(struct.pack(">b", 2))  # magic = 2
    after_len.extend(struct.pack(">I", checksum))
    after_len.extend(crc_region)

    return struct.pack(">qi", base_offset, len(after_len)) + bytes(after_len)


def decode_record_batches(data: bytes, logs=None) -> List[List[Tuple[Optional[bytes], Optional[bytes]]]]:
    """Decode all RecordBatch v2 entries from raw bytes into [[(key, value), ...], ...]."""
    batches: List[List[Tuple[Optional[bytes], Optional[bytes]]]] = []
    pos = 0
    while pos < len(data):
        if pos + 12 > len(data):
            fail(f"Truncated RecordBatch header at byte {pos} (total {len(data)}).", logs() if callable(logs) else logs)
        _base_offset, batch_length = struct.unpack_from(">qi", data, pos)
        batch_end = pos + 12 + batch_length
        if batch_length < 49 or batch_end > len(data):
            fail(
                f"Invalid RecordBatch length {batch_length} at offset {pos} (total {len(data)}).",
                logs() if callable(logs) else logs,
            )
        count = struct.unpack_from(">i", data, pos + 12 + 45)[0]
        r = Reader(data, pos + 12 + 49, logs=logs)
        recs: List[Tuple[Optional[bytes], Optional[bytes]]] = []
        for _ in range(count):
            rec_len = r.read_varint("record.length")
            rec_end = r.pos + rec_len
            _attrs = r.read_i8("record.attributes")
            _ts_delta = r.read_varint("record.timestampDelta")
            _off_delta = r.read_varint("record.offsetDelta")
            key_len = r.read_varint("record.keyLength")
            key = None if key_len < 0 else r.read_bytes(key_len, "record.key")
            val_len = r.read_varint("record.valueLength")
            val = None if val_len < 0 else r.read_bytes(val_len, "record.value")
            r.pos = rec_end
            recs.append((key, val))
        batches.append(recs)
        pos = batch_end
    return batches


# --------------------------------------------------------------------------- #
# KRaft cluster fixture builders
# --------------------------------------------------------------------------- #
def _topic_record_value(name: str, topic_id: bytes) -> bytes:
    out = bytearray()
    out.extend(struct.pack(">bbb", 1, 2, 0))  # frame_version=1, type=2 (Topic), version=0
    out.extend(encode_compact_string(name))
    out.extend(topic_id)
    out.append(0)  # TAG_BUFFER
    return bytes(out)


def _partition_record_value(
    partition_id: int,
    topic_id: bytes,
    replicas: List[int],
    isr: List[int],
    leader_id: int,
    leader_epoch: int = 0,
    partition_epoch: int = 0,
) -> bytes:
    out = bytearray()
    out.extend(struct.pack(">bbb", 1, 3, 1))  # frame_version=1, type=3 (Partition), version=1
    out.extend(struct.pack(">i", partition_id))
    out.extend(topic_id)
    out.extend(encode_compact_i32_array(replicas))
    out.extend(encode_compact_i32_array(isr))
    out.extend(encode_compact_array_len(0))  # removing_replicas
    out.extend(encode_compact_array_len(0))  # adding_replicas
    out.extend(struct.pack(">iii", leader_id, leader_epoch, partition_epoch))
    out.extend(encode_compact_uuid_array([b"\x11" * 16] * len(replicas)))  # directories (v1)
    out.append(0)  # TAG_BUFFER
    return bytes(out)


def _feature_level_record_value(name: str = "metadata.version", level: int = 20) -> bytes:
    out = bytearray()
    out.extend(struct.pack(">bbb", 1, 12, 0))  # frame_version=1, type=12 (FeatureLevel), version=0
    out.extend(encode_compact_string(name))
    out.extend(struct.pack(">h", level))
    out.append(0)  # TAG_BUFFER
    return bytes(out)


@dataclass
class PartitionFixture:
    partition_id: int
    leader_id: int = 1
    leader_epoch: int = 0
    replicas: List[int] = field(default_factory=lambda: [1])
    isr: List[int] = field(default_factory=lambda: [1])
    batches: List[bytes] = field(default_factory=list)


@dataclass
class TopicFixture:
    name: str
    topic_id: bytes = field(default_factory=lambda: uuid.uuid4().bytes)
    partitions: List[PartitionFixture] = field(default_factory=list)


def create_kraft_cluster(tmp_path: Path, topics: List[TopicFixture]) -> Tuple[Path, Path]:
    """Create a realistic KRaft log dir + server.properties under tmp_path.

    Returns (log_dir, server_properties_path).
    """
    log_dir = tmp_path / "kraft-combined-logs"
    meta_dir = log_dir / "__cluster_metadata-0"
    meta_dir.mkdir(parents=True, exist_ok=True)

    meta_batches = [
        encode_record_batch([encode_record(_feature_level_record_value())], base_offset=0),
    ]
    next_offset = 1
    for t in topics:
        recs = [encode_record(_topic_record_value(t.name, t.topic_id), offset_delta=0)]
        for i, p in enumerate(t.partitions, start=1):
            recs.append(
                encode_record(
                    _partition_record_value(
                        p.partition_id,
                        t.topic_id,
                        p.replicas,
                        p.isr,
                        p.leader_id,
                        p.leader_epoch,
                    ),
                    offset_delta=i,
                )
            )
        meta_batches.append(encode_record_batch(recs, base_offset=next_offset))
        next_offset += len(recs)

    (meta_dir / "00000000000000000000.log").write_bytes(b"".join(meta_batches))

    for t in topics:
        for p in t.partitions:
            pdir = log_dir / f"{t.name}-{p.partition_id}"
            pdir.mkdir(parents=True, exist_ok=True)
            log_file = pdir / "00000000000000000000.log"
            if p.batches:
                log_file.write_bytes(b"".join(p.batches))
            else:
                log_file.write_bytes(b"")

    props = tmp_path / "server.properties"
    props.write_text(
        "# Generated by Kafka course tests\n"
        "process.roles=broker,controller\n"
        "node.id=1\n"
        f"log.dirs={log_dir}\n",
        encoding="utf-8",
    )
    return log_dir, props


# --------------------------------------------------------------------------- #
# Wire request builders & exchange helpers
# --------------------------------------------------------------------------- #
def frame_request(
    api_key: int,
    api_version: int,
    correlation_id: int,
    body: bytes = b"",
    client_id: Optional[str] = "byo-kafka-tester",
) -> bytes:
    header = bytearray()
    header.extend(struct.pack(">hhi", api_key, api_version, correlation_id))
    header.extend(encode_nullable_string(client_id))
    header.append(0)  # TAG_BUFFER (header v2)
    payload = bytes(header) + body
    return struct.pack(">i", len(payload)) + payload


def build_api_versions_request(
    correlation_id: int,
    api_version: int = 4,
    client_name: str = "kafka-cli",
    client_version: str = "1.0.0",
) -> bytes:
    body = bytearray()
    body.extend(encode_compact_string(client_name))
    body.extend(encode_compact_string(client_version))
    body.append(0)  # TAG_BUFFER
    return frame_request(API_API_VERSIONS, api_version, correlation_id, bytes(body))


def build_describe_topic_partitions_request(
    correlation_id: int, topic_names: List[str], response_partition_limit: int = 100
) -> bytes:
    body = bytearray()
    body.extend(encode_compact_array_len(len(topic_names)))
    for name in topic_names:
        body.extend(encode_compact_string(name))
        body.append(0)  # TAG_BUFFER
    body.extend(struct.pack(">i", response_partition_limit))
    body.extend(struct.pack(">b", -1))  # cursor = null
    body.append(0)  # TAG_BUFFER
    return frame_request(API_DESCRIBE_TOPIC_PARTITIONS, 0, correlation_id, bytes(body))


def build_fetch_request(
    correlation_id: int,
    topics: List[Tuple[bytes, List[int]]],
    max_wait_ms: int = 500,
    min_bytes: int = 1,
    max_bytes: int = 52428800,
) -> bytes:
    body = bytearray()
    body.extend(struct.pack(">iiibii", max_wait_ms, min_bytes, max_bytes, 0, 0, -1))
    body.extend(encode_compact_array_len(len(topics)))
    for topic_id, partitions in topics:
        body.extend(topic_id)
        body.extend(encode_compact_array_len(len(partitions)))
        for p in partitions:
            body.extend(struct.pack(">iiqiqi", p, -1, 0, -1, -1, 1048576))
            body.append(0)  # TAG_BUFFER
        body.append(0)  # TAG_BUFFER
    body.extend(encode_compact_array_len(0))  # forgotten_topics_data
    body.extend(encode_compact_string(""))  # rack_id
    body.append(0)  # TAG_BUFFER
    return frame_request(API_FETCH, 16, correlation_id, bytes(body))


def build_produce_request(
    correlation_id: int,
    topics: List[Tuple[str, List[Tuple[int, bytes]]]],
    acks: int = -1,
    timeout_ms: int = 5000,
) -> bytes:
    body = bytearray()
    body.extend(encode_compact_string(None))  # transactional_id = null
    body.extend(struct.pack(">hi", acks, timeout_ms))
    body.extend(encode_compact_array_len(len(topics)))
    for topic_name, partitions in topics:
        body.extend(encode_compact_string(topic_name))
        body.extend(encode_compact_array_len(len(partitions)))
        for part_index, records in partitions:
            body.extend(struct.pack(">i", part_index))
            body.extend(encode_compact_bytes(records))
            body.append(0)  # TAG_BUFFER
        body.append(0)  # TAG_BUFFER
    body.append(0)  # TAG_BUFFER
    return frame_request(API_PRODUCE, 11, correlation_id, bytes(body))


def send_and_recv(sock: socket.socket, payload: bytes, logs=None, timeout: float = 5) -> bytes:
    sock.settimeout(timeout)
    sock.sendall(payload)
    size_bytes = recv_exact(sock, 4, timeout=timeout, logs=logs)
    (msg_size,) = struct.unpack(">i", size_bytes)
    if msg_size < 4:
        fail(
            f"Invalid Kafka response message_size={msg_size}. Expected at least 4 bytes for correlation_id.",
            logs() if callable(logs) else logs,
        )
    return recv_exact(sock, msg_size, timeout=timeout, logs=logs)


def parse_api_versions_response(frame: bytes, logs=None) -> Tuple[int, int, Dict[int, Tuple[int, int]]]:
    """Return (correlation_id, error_code, {api_key: (min_ver, max_ver)})."""
    r = Reader(frame, logs=logs)
    corr_id = r.read_i32("correlation_id")
    err_code = r.read_i16("error_code")
    apis: Dict[int, Tuple[int, int]] = {}
    if r.remaining() > 0:
        count = r.read_compact_array_len("api_keys")
        for _ in range(max(count, 0)):
            key = r.read_i16("api_key")
            min_v = r.read_i16("min_version")
            max_v = r.read_i16("max_version")
            r.skip_tag_buffer("api_key.tag_buffer")
            apis[key] = (min_v, max_v)
        if r.remaining() >= 4:
            _throttle = r.read_i32("throttle_time_ms")
        if r.remaining() >= 1:
            r.skip_tag_buffer("tag_buffer")
    return corr_id, err_code, apis


def parse_describe_topic_partitions_response(frame: bytes, logs=None) -> Tuple[int, List[dict]]:
    r = Reader(frame, logs=logs)
    corr_id = r.read_i32("correlation_id")
    r.skip_tag_buffer("header.tag_buffer")
    _throttle = r.read_i32("throttle_time_ms")
    topic_count = r.read_compact_array_len("topics")
    topics: List[dict] = []
    for _ in range(max(topic_count, 0)):
        err_code = r.read_i16("topic.error_code")
        name = r.read_compact_string("topic.name")
        topic_id = r.read_uuid("topic.topic_id")
        is_internal = r.read_i8("topic.is_internal")
        part_count = r.read_compact_array_len("topic.partitions")
        partitions = []
        for _ in range(max(part_count, 0)):
            p_err = r.read_i16("partition.error_code")
            p_idx = r.read_i32("partition.index")
            leader = r.read_i32("partition.leader_id")
            leader_epoch = r.read_i32("partition.leader_epoch")
            rep_len = r.read_compact_array_len("partition.replica_nodes")
            replicas = [r.read_i32("replica") for _ in range(max(rep_len, 0))]
            isr_len = r.read_compact_array_len("partition.isr_nodes")
            isr = [r.read_i32("isr") for _ in range(max(isr_len, 0))]
            elr_len = r.read_compact_array_len("partition.elr")
            for _ in range(max(elr_len, 0)):
                r.read_i32("elr")
            last_elr_len = r.read_compact_array_len("partition.last_known_elr")
            for _ in range(max(last_elr_len, 0)):
                r.read_i32("last_known_elr")
            off_len = r.read_compact_array_len("partition.offline_replicas")
            for _ in range(max(off_len, 0)):
                r.read_i32("offline_replica")
            r.skip_tag_buffer("partition.tag_buffer")
            partitions.append({
                "error_code": p_err,
                "partition_index": p_idx,
                "leader_id": leader,
                "leader_epoch": leader_epoch,
                "replicas": replicas,
                "isr": isr,
            })
        auth_ops = r.read_i32("topic.authorized_operations")
        r.skip_tag_buffer("topic.tag_buffer")
        topics.append({
            "error_code": err_code,
            "name": name,
            "topic_id": topic_id,
            "is_internal": is_internal,
            "partitions": partitions,
            "authorized_operations": auth_ops,
        })
    next_cursor = r.read_i8("next_cursor")
    if next_cursor != -1:
        fail(f"Expected next_cursor=-1 (null), got {next_cursor}", logs() if callable(logs) else logs)
    r.skip_tag_buffer("tag_buffer")
    return corr_id, topics


def parse_fetch_response(frame: bytes, logs=None) -> Tuple[int, int, int, List[dict]]:
    r = Reader(frame, logs=logs)
    corr_id = r.read_i32("correlation_id")
    r.skip_tag_buffer("header.tag_buffer")
    _throttle = r.read_i32("throttle_time_ms")
    top_err = r.read_i16("error_code")
    session_id = r.read_i32("session_id")
    resp_count = r.read_compact_array_len("responses")
    responses: List[dict] = []
    for _ in range(max(resp_count, 0)):
        topic_id = r.read_uuid("response.topic_id")
        part_count = r.read_compact_array_len("response.partitions")
        partitions = []
        for _ in range(max(part_count, 0)):
            p_idx = r.read_i32("partition.index")
            p_err = r.read_i16("partition.error_code")
            hw = r.read_i64("partition.high_watermark")
            lso = r.read_i64("partition.last_stable_offset")
            log_start = r.read_i64("partition.log_start_offset")
            aborted_len = r.read_compact_array_len("partition.aborted_transactions")
            for _ in range(max(aborted_len, 0)):
                r.read_i64("aborted.producer_id")
                r.read_i64("aborted.first_offset")
                r.skip_tag_buffer("aborted.tag_buffer")
            pref_replica = r.read_i32("partition.preferred_read_replica")
            records = r.read_compact_bytes("partition.records")
            r.skip_tag_buffer("partition.tag_buffer")
            partitions.append({
                "partition_index": p_idx,
                "error_code": p_err,
                "high_watermark": hw,
                "last_stable_offset": lso,
                "log_start_offset": log_start,
                "preferred_read_replica": pref_replica,
                "records": records or b"",
            })
        r.skip_tag_buffer("response.tag_buffer")
        responses.append({"topic_id": topic_id, "partitions": partitions})
    r.skip_tag_buffer("tag_buffer")
    return corr_id, top_err, session_id, responses


def parse_produce_response(frame: bytes, logs=None) -> Tuple[int, List[dict]]:
    r = Reader(frame, logs=logs)
    corr_id = r.read_i32("correlation_id")
    r.skip_tag_buffer("header.tag_buffer")
    resp_count = r.read_compact_array_len("responses")
    responses: List[dict] = []
    for _ in range(max(resp_count, 0)):
        name = r.read_compact_string("response.name")
        part_count = r.read_compact_array_len("response.partition_responses")
        partitions = []
        for _ in range(max(part_count, 0)):
            p_idx = r.read_i32("partition.index")
            p_err = r.read_i16("partition.error_code")
            base_offset = r.read_i64("partition.base_offset")
            append_time = r.read_i64("partition.log_append_time_ms")
            log_start = r.read_i64("partition.log_start_offset")
            rec_err_len = r.read_compact_array_len("partition.record_errors")
            for _ in range(max(rec_err_len, 0)):
                r.read_i32("record_error.batch_index")
                r.read_compact_string("record_error.message")
                r.skip_tag_buffer("record_error.tag_buffer")
            err_msg = r.read_compact_string("partition.error_message")
            r.skip_tag_buffer("partition.tag_buffer")
            partitions.append({
                "index": p_idx,
                "error_code": p_err,
                "base_offset": base_offset,
                "log_append_time_ms": append_time,
                "log_start_offset": log_start,
                "error_message": err_msg,
            })
        r.skip_tag_buffer("response.tag_buffer")
        responses.append({"name": name, "partitions": partitions})
    _throttle = r.read_i32("throttle_time_ms")
    r.skip_tag_buffer("tag_buffer")
    return corr_id, responses
