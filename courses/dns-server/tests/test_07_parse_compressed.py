"""Stage 7 — Parse compressed packet: handle multiple questions with 0xC0 name pointers."""
import random
import struct

from harness import expect_eq, server, udp_query
from dns_helpers import (
    DNS_CLASS_IN,
    DNS_TYPE_A,
    HEADER_SIZE,
    PORT,
    build_header,
    build_pointer,
    encode_labels,
    parse_message,
)


def _build_compressed_two_questions(packet_id: int) -> bytes:
    """Build a packet with:
    Q1: abc.longassdomainname.com  (offset 12; suffix 'longassdomainname.com' starts at 16)
    Q2: def.<ptr 16>               -> def.longassdomainname.com
    """
    header = build_header(packet_id, qr=0, opcode=0, rd=1, qdcount=2)
    q1_name = encode_labels("abc.longassdomainname.com")
    q1 = q1_name + struct.pack("!HH", DNS_TYPE_A, DNS_CLASS_IN)
    suffix_offset = HEADER_SIZE + len(b"\x03abc")
    q2_name = b"\x03def" + build_pointer(suffix_offset)
    q2 = q2_name + struct.pack("!HH", DNS_TYPE_A, DNS_CLASS_IN)
    return header + q1 + q2


def _build_chained_compressed_questions(packet_id: int) -> bytes:
    """Build a 3-question packet containing a chained compression pointer:
    Q1: a.sub.example.com       (offset 12; 'sub.example.com' at 14)
    Q2: b.<ptr 14>              -> b.sub.example.com (starts at q2_offset)
    Q3: c.<ptr q2_offset>       -> c.b.sub.example.com
    """
    header = build_header(packet_id, qr=0, opcode=0, rd=1, qdcount=3)
    q1 = encode_labels("a.sub.example.com") + struct.pack("!HH", DNS_TYPE_A, DNS_CLASS_IN)
    sub_offset = HEADER_SIZE + len(b"\x01a")
    q2_offset = HEADER_SIZE + len(q1)
    q2 = b"\x01b" + build_pointer(sub_offset) + struct.pack("!HH", DNS_TYPE_A, DNS_CLASS_IN)
    q3 = b"\x01c" + build_pointer(q2_offset) + struct.pack("!HH", DNS_TYPE_A, DNS_CLASS_IN)
    return header + q1 + q2 + q3


def test_decompresses_two_questions():
    packet_id = random.randint(1, 65535)
    query = _build_compressed_two_questions(packet_id)
    expected = ["abc.longassdomainname.com", "def.longassdomainname.com"]
    with server(port=PORT, udp=True) as prog:
        raw = udp_query(PORT, query, logs=prog.logs)
        msg = parse_message(raw, logs=prog.logs)
        logs = prog.logs()

        expect_eq(msg.header.id, packet_id, "header ID", logs=logs)
        expect_eq(msg.header.qr, 1, "QR flag", logs=logs)
        expect_eq(msg.header.rd, 1, "RD flag", logs=logs)
        expect_eq(msg.header.rcode, 0, "RCODE", logs=logs)
        expect_eq(msg.header.qdcount, 2, "QDCOUNT", logs=logs)
        expect_eq(msg.header.ancount, 2, "ANCOUNT", logs=logs)
        expect_eq([q.name for q in msg.questions], expected, "decoded question names", logs=logs)
        expect_eq([a.name for a in msg.answers], expected, "answer names", logs=logs)
        for ans in msg.answers:
            expect_eq(ans.rtype, DNS_TYPE_A, f"answer type for {ans.name}", logs=logs)
            expect_eq(ans.rclass, DNS_CLASS_IN, f"answer class for {ans.name}", logs=logs)
            expect_eq(len(ans.rdata), 4, f"answer IPv4 length for {ans.name}", logs=logs)


def test_decompresses_chained_pointers():
    packet_id = random.randint(1, 65535)
    query = _build_chained_compressed_questions(packet_id)
    expected = ["a.sub.example.com", "b.sub.example.com", "c.b.sub.example.com"]
    with server(port=PORT, udp=True) as prog:
        raw = udp_query(PORT, query, logs=prog.logs)
        msg = parse_message(raw, logs=prog.logs)
        logs = prog.logs()

        expect_eq(msg.header.qdcount, 3, "QDCOUNT", logs=logs)
        expect_eq(msg.header.ancount, 3, "ANCOUNT", logs=logs)
        expect_eq([q.name for q in msg.questions], expected, "chained decoded question names", logs=logs)
        expect_eq([a.name for a in msg.answers], expected, "chained answer names", logs=logs)
