"""DNS wire-format helpers used by the DNS server stage tests."""

from __future__ import annotations

import socket
import struct
import threading
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Callable, Iterator

from harness import fail

PORT = 2053
HEADER_SIZE = 12
HEADER_FMT = "!HHHHHH"
DNS_TYPE_A = 1
DNS_CLASS_IN = 1


@dataclass
class Header:
    id: int
    qr: int = 0
    opcode: int = 0
    aa: int = 0
    tc: int = 0
    rd: int = 0
    ra: int = 0
    z: int = 0
    rcode: int = 0
    qdcount: int = 0
    ancount: int = 0
    nscount: int = 0
    arcount: int = 0


@dataclass
class Question:
    name: str
    qtype: int
    qclass: int


@dataclass
class Answer:
    name: str
    rtype: int
    rclass: int
    ttl: int
    rdata: bytes


@dataclass
class Message:
    header: Header
    questions: list[Question] = field(default_factory=list)
    answers: list[Answer] = field(default_factory=list)
    raw: bytes = b""
    end_offset: int = HEADER_SIZE


def encode_labels(domain: str) -> bytes:
    """Encode a domain name as RFC 1035 length-prefixed labels terminated by \\x00."""
    if not domain or domain == ".":
        return b"\x00"
    out = bytearray()
    for label in domain.rstrip(".").split("."):
        encoded = label.encode("ascii")
        out.append(len(encoded))
        out.extend(encoded)
    out.append(0)
    return bytes(out)


def build_header(
    packet_id: int = 1234,
    *,
    qr: int = 0,
    opcode: int = 0,
    aa: int = 0,
    tc: int = 0,
    rd: int = 0,
    ra: int = 0,
    z: int = 0,
    rcode: int = 0,
    qdcount: int = 0,
    ancount: int = 0,
    nscount: int = 0,
    arcount: int = 0,
) -> bytes:
    flags = (
        ((qr & 0x1) << 15)
        | ((opcode & 0xF) << 11)
        | ((aa & 0x1) << 10)
        | ((tc & 0x1) << 9)
        | ((rd & 0x1) << 8)
        | ((ra & 0x1) << 7)
        | ((z & 0x7) << 4)
        | (rcode & 0xF)
    )
    return struct.pack(HEADER_FMT, packet_id & 0xFFFF, flags, qdcount, ancount, nscount, arcount)


def build_question(name: str, qtype: int = DNS_TYPE_A, qclass: int = DNS_CLASS_IN) -> bytes:
    return encode_labels(name) + struct.pack("!HH", qtype, qclass)


def build_answer(
    name: str,
    rdata: bytes,
    *,
    rtype: int = DNS_TYPE_A,
    rclass: int = DNS_CLASS_IN,
    ttl: int = 60,
) -> bytes:
    return encode_labels(name) + struct.pack("!HHIH", rtype, rclass, ttl, len(rdata)) + rdata


def build_query(
    domains: list[str] | tuple[str, ...],
    *,
    packet_id: int = 1234,
    opcode: int = 0,
    rd: int = 0,
    qtype: int = DNS_TYPE_A,
    qclass: int = DNS_CLASS_IN,
) -> bytes:
    header = build_header(packet_id, qr=0, opcode=opcode, rd=rd, qdcount=len(domains))
    questions = b"".join(build_question(d, qtype=qtype, qclass=qclass) for d in domains)
    return header + questions


def build_pointer(offset: int) -> bytes:
    return struct.pack("!H", 0xC000 | (offset & 0x3FFF))


def _log_text(logs) -> str | None:
    return logs() if callable(logs) else logs


def decode_name(data: bytes, offset: int, logs=None) -> tuple[str, int]:
    """Decode an RFC 1035 domain name, supporting compression pointers."""
    labels: list[str] = []
    pos = offset
    next_offset: int | None = None
    seen: set[int] = set()

    while True:
        if pos >= len(data):
            fail(
                f"DNS packet truncated while reading a domain name at byte {pos} "
                f"(packet length is {len(data)}). Did you forget the trailing \\x00 byte?",
                _log_text(logs),
            )
        if pos in seen:
            fail(
                f"DNS compression pointer loop detected at byte {pos}. Packet bytes: {data.hex()}",
                _log_text(logs),
            )
        seen.add(pos)

        length = data[pos]
        if length == 0:
            if next_offset is None:
                next_offset = pos + 1
            break
        if (length & 0xC0) == 0xC0:
            if pos + 1 >= len(data):
                fail(
                    f"Truncated compression pointer at byte {pos} (packet length is {len(data)}).",
                    _log_text(logs),
                )
            ptr = ((length & 0x3F) << 8) | data[pos + 1]
            if ptr >= len(data):
                fail(
                    f"Compression pointer at byte {pos} jumps to offset {ptr}, "
                    f"which is outside the {len(data)}-byte packet.",
                    _log_text(logs),
                )
            if next_offset is None:
                next_offset = pos + 2
            pos = ptr
            continue
        if length > 63:
            fail(
                f"Invalid label length byte {length} (0x{length:02x}) at byte {pos}. "
                "Standard labels must be 1-63 bytes; compression pointers start with 0xC0.",
                _log_text(logs),
            )
        pos += 1
        end = pos + length
        if end > len(data):
            fail(
                f"Label starting at byte {pos - 1} claims length {length}, "
                f"but only {len(data) - pos} byte(s) remain in the packet.",
                _log_text(logs),
            )
        try:
            labels.append(data[pos:end].decode("ascii"))
        except UnicodeDecodeError:
            fail(
                f"Label bytes {data[pos:end]!r} at offset {pos} are not valid ASCII.",
                _log_text(logs),
            )
        pos = end

    return ".".join(labels), next_offset if next_offset is not None else pos + 1


def parse_header(data: bytes, logs=None) -> Header:
    if len(data) < HEADER_SIZE:
        fail(
            f"DNS header must be at least {HEADER_SIZE} bytes, got {len(data)} byte(s): {data!r}. "
            "Use struct.pack('!HHHHHH', ...) to pack the 6 16-bit header fields.",
            _log_text(logs),
        )
    packet_id, flags, qdcount, ancount, nscount, arcount = struct.unpack_from(HEADER_FMT, data, 0)
    return Header(
        id=packet_id,
        qr=(flags >> 15) & 0x1,
        opcode=(flags >> 11) & 0xF,
        aa=(flags >> 10) & 0x1,
        tc=(flags >> 9) & 0x1,
        rd=(flags >> 8) & 0x1,
        ra=(flags >> 7) & 0x1,
        z=(flags >> 4) & 0x7,
        rcode=flags & 0xF,
        qdcount=qdcount,
        ancount=ancount,
        nscount=nscount,
        arcount=arcount,
    )


def parse_message(data: bytes, logs=None) -> Message:
    header = parse_header(data, logs=logs)
    offset = HEADER_SIZE
    questions: list[Question] = []
    for i in range(header.qdcount):
        name, offset = decode_name(data, offset, logs=logs)
        if offset + 4 > len(data):
            fail(
                f"Question {i + 1} ({name!r}) is missing its 4-byte type/class trailer "
                f"(expected 4 bytes at offset {offset}, packet length is {len(data)}).",
                _log_text(logs),
            )
        qtype, qclass = struct.unpack_from("!HH", data, offset)
        offset += 4
        questions.append(Question(name=name, qtype=qtype, qclass=qclass))

    answers: list[Answer] = []
    for i in range(header.ancount):
        name, offset = decode_name(data, offset, logs=logs)
        if offset + 10 > len(data):
            fail(
                f"Answer {i + 1} ({name!r}) is missing its 10-byte type/class/TTL/rdlength fields "
                f"(expected 10 bytes at offset {offset}, packet length is {len(data)}).",
                _log_text(logs),
            )
        rtype, rclass, ttl, rdlength = struct.unpack_from("!HHIH", data, offset)
        offset += 10
        if offset + rdlength > len(data):
            fail(
                f"Answer {i + 1} ({name!r}) claims rdlength={rdlength}, "
                f"but only {len(data) - offset} byte(s) remain in the packet.",
                _log_text(logs),
            )
        rdata = data[offset : offset + rdlength]
        offset += rdlength
        answers.append(Answer(name=name, rtype=rtype, rclass=rclass, ttl=ttl, rdata=rdata))

    return Message(header=header, questions=questions, answers=answers, raw=data, end_offset=offset)


def format_ipv4(rdata: bytes) -> str:
    return socket.inet_ntop(socket.AF_INET, rdata)


@contextmanager
def mock_resolver(handler: Callable[[Message, bytes], bytes]) -> Iterator[tuple[int, list[Message]]]:
    """Run an in-process UDP fake DNS resolver on an ephemeral localhost port.

    Yields ``(port, received_messages)``. Each incoming packet is parsed and
    passed to ``handler(message, raw_bytes)`` which returns the UDP reply bytes.
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("127.0.0.1", 0))
    sock.settimeout(0.1)
    port = sock.getsockname()[1]
    received: list[Message] = []
    stop = threading.Event()

    def serve() -> None:
        while not stop.is_set():
            try:
                data, addr = sock.recvfrom(4096)
            except socket.timeout:
                continue
            except OSError:
                break
            msg = parse_message(data)
            received.append(msg)
            reply = handler(msg, data)
            sock.sendto(reply, addr)

    thread = threading.Thread(target=serve, daemon=True)
    thread.start()
    try:
        yield port, received
    finally:
        stop.set()
        sock.close()
        thread.join(timeout=2)
