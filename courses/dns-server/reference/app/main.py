"""Reference solution for Build your own DNS server (all stages)."""

from __future__ import annotations

import argparse
import socket
import struct
from dataclasses import dataclass

HOST = "127.0.0.1"
PORT = 2053
HEADER_SIZE = 12
HEADER_FMT = "!HHHHHH"
DEFAULT_TTL = 60
DEFAULT_IP = b"\x08\x08\x08\x08"  # 8.8.8.8
DNS_TYPE_A = 1
DNS_CLASS_IN = 1


@dataclass
class DnsHeader:
    packet_id: int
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

    def pack(self) -> bytes:
        flags = (
            ((self.qr & 0x1) << 15)
            | ((self.opcode & 0xF) << 11)
            | ((self.aa & 0x1) << 10)
            | ((self.tc & 0x1) << 9)
            | ((self.rd & 0x1) << 8)
            | ((self.ra & 0x1) << 7)
            | ((self.z & 0x7) << 4)
            | (self.rcode & 0xF)
        )
        return struct.pack(
            HEADER_FMT,
            self.packet_id & 0xFFFF,
            flags,
            self.qdcount & 0xFFFF,
            self.ancount & 0xFFFF,
            self.nscount & 0xFFFF,
            self.arcount & 0xFFFF,
        )

    @classmethod
    def unpack(cls, data: bytes) -> "DnsHeader":
        packet_id, flags, qdcount, ancount, nscount, arcount = struct.unpack_from(HEADER_FMT, data, 0)
        return cls(
            packet_id=packet_id,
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


@dataclass
class DnsQuestion:
    name: str
    qtype: int = DNS_TYPE_A
    qclass: int = DNS_CLASS_IN

    def pack(self) -> bytes:
        return encode_name(self.name) + struct.pack("!HH", self.qtype, self.qclass)


@dataclass
class DnsAnswer:
    name: str
    rtype: int
    rclass: int
    ttl: int
    rdata: bytes

    def pack(self) -> bytes:
        return encode_name(self.name) + struct.pack("!HHIH", self.rtype, self.rclass, self.ttl, len(self.rdata)) + self.rdata


def encode_name(domain: str) -> bytes:
    """Encode a domain name into length-prefixed DNS labels ending with a null byte."""
    if not domain or domain == ".":
        return b"\x00"
    parts = domain.rstrip(".").split(".")
    out = bytearray()
    for part in parts:
        raw = part.encode("ascii")
        out.append(len(raw))
        out.extend(raw)
    out.append(0)
    return bytes(out)


def decode_name(data: bytes, offset: int) -> tuple[str, int]:
    """Decode a DNS domain name starting at ``offset``, following 0xC0 compression pointers."""
    labels: list[str] = []
    pos = offset
    next_offset: int | None = None
    seen: set[int] = set()

    while True:
        if pos >= len(data):
            raise ValueError(f"Truncated domain name at offset {pos}")
        if pos in seen:
            raise ValueError(f"Compression pointer loop detected at offset {pos}")
        seen.add(pos)

        length = data[pos]
        if length == 0:
            if next_offset is None:
                next_offset = pos + 1
            break
        if (length & 0xC0) == 0xC0:
            if pos + 1 >= len(data):
                raise ValueError(f"Truncated compression pointer at offset {pos}")
            ptr = ((length & 0x3F) << 8) | data[pos + 1]
            if next_offset is None:
                next_offset = pos + 2
            pos = ptr
            continue

        pos += 1
        end = pos + length
        if end > len(data):
            raise ValueError(f"Truncated label at offset {pos - 1}")
        labels.append(data[pos:end].decode("ascii"))
        pos = end

    return ".".join(labels), next_offset if next_offset is not None else pos + 1


def parse_message(data: bytes) -> tuple[DnsHeader, list[DnsQuestion], list[DnsAnswer]]:
    header = DnsHeader.unpack(data)
    offset = HEADER_SIZE
    questions: list[DnsQuestion] = []
    for _ in range(header.qdcount):
        name, offset = decode_name(data, offset)
        qtype, qclass = struct.unpack_from("!HH", data, offset)
        offset += 4
        questions.append(DnsQuestion(name=name, qtype=qtype, qclass=qclass))

    answers: list[DnsAnswer] = []
    for _ in range(header.ancount):
        if offset >= len(data):
            break
        name, offset = decode_name(data, offset)
        rtype, rclass, ttl, rdlength = struct.unpack_from("!HHIH", data, offset)
        offset += 10
        rdata = data[offset : offset + rdlength]
        offset += rdlength
        answers.append(DnsAnswer(name=name, rtype=rtype, rclass=rclass, ttl=ttl, rdata=rdata))

    return header, questions, answers


def forward_question(
    upstream: socket.socket,
    resolver_addr: tuple[str, int],
    req_header: DnsHeader,
    question: DnsQuestion,
) -> tuple[list[DnsAnswer], int]:
    """Forward a single uncompressed question to the upstream resolver and return its answers and rcode."""
    fwd_header = DnsHeader(
        packet_id=req_header.packet_id,
        qr=0,
        opcode=req_header.opcode,
        rd=req_header.rd,
        qdcount=1,
    )
    payload = fwd_header.pack() + question.pack()
    upstream.sendto(payload, resolver_addr)
    reply, _ = upstream.recvfrom(4096)
    resp_header, _resp_questions, resp_answers = parse_message(reply)
    return resp_answers, resp_header.rcode


def build_response(
    request: bytes,
    upstream: socket.socket | None = None,
    resolver_addr: tuple[str, int] | None = None,
) -> bytes:
    req_header, questions, _ = parse_message(request)

    if req_header.opcode != 0:
        resp_header = DnsHeader(
            packet_id=req_header.packet_id,
            qr=1,
            opcode=req_header.opcode,
            rd=req_header.rd,
            rcode=4,  # Not Implemented
            qdcount=len(questions),
            ancount=0,
        )
        return resp_header.pack() + b"".join(q.pack() for q in questions)

    answers: list[DnsAnswer] = []
    rcode = 0
    if upstream is not None and resolver_addr is not None:
        for q in questions:
            fwd_answers, fwd_rcode = forward_question(upstream, resolver_addr, req_header, q)
            if fwd_rcode != 0 and rcode == 0:
                rcode = fwd_rcode
            answers.extend(fwd_answers)
    else:
        for q in questions:
            answers.append(
                DnsAnswer(
                    name=q.name,
                    rtype=DNS_TYPE_A,
                    rclass=DNS_CLASS_IN,
                    ttl=DEFAULT_TTL,
                    rdata=DEFAULT_IP,
                )
            )

    resp_header = DnsHeader(
        packet_id=req_header.packet_id,
        qr=1,
        opcode=req_header.opcode,
        rd=req_header.rd,
        rcode=rcode,
        qdcount=len(questions),
        ancount=len(answers),
    )
    body = b"".join(q.pack() for q in questions) + b"".join(a.pack() for a in answers)
    return resp_header.pack() + body


def parse_resolver(value: str) -> tuple[str, int]:
    host, sep, port_str = value.rpartition(":")
    if not sep or not host or not port_str.isdigit():
        raise argparse.ArgumentTypeError(f"Expected <ip>:<port>, got {value!r}")
    return host, int(port_str)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build your own DNS server")
    parser.add_argument("--resolver", type=parse_resolver, default=None, help="Upstream resolver as <ip>:<port>")
    args = parser.parse_args()

    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    udp_socket.bind((HOST, PORT))

    upstream = None
    if args.resolver is not None:
        upstream = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        upstream.settimeout(3.0)

    try:
        while True:
            try:
                data, source = udp_socket.recvfrom(512)
                if len(data) < HEADER_SIZE:
                    udp_socket.sendto(b"", source)
                    continue
                response = build_response(data, upstream=upstream, resolver_addr=args.resolver)
                udp_socket.sendto(response, source)
            except Exception as exc:  # noqa: BLE001
                print(f"Error handling packet: {exc}")
    finally:
        udp_socket.close()
        if upstream is not None:
            upstream.close()


if __name__ == "__main__":
    main()
