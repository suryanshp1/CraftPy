"""Stage 8 — Forwarding Server: split multi-question packets, forward via --resolver, merge answers."""
import random
import struct

from harness import expect_eq, server, udp_query
from dns_helpers import (
    DNS_CLASS_IN,
    DNS_TYPE_A,
    HEADER_SIZE,
    PORT,
    build_answer,
    build_header,
    build_pointer,
    build_query,
    build_question,
    encode_labels,
    mock_resolver,
    parse_message,
)


def _random_ipv4() -> bytes:
    return bytes([random.randint(1, 223), random.randint(0, 255), random.randint(0, 255), random.randint(1, 254)])


def _make_upstream_handler(records: dict[str, tuple[bytes, int]]):
    def handle(msg, _raw):
        answers = []
        for q in msg.questions:
            ip_bytes, ttl = records[q.name]
            answers.append(build_answer(q.name, ip_bytes, rtype=q.qtype, rclass=q.qclass, ttl=ttl))
        header = build_header(
            msg.header.id,
            qr=1,
            opcode=msg.header.opcode,
            rd=msg.header.rd,
            rcode=0,
            qdcount=len(msg.questions),
            ancount=len(answers),
        )
        questions = b"".join(build_question(q.name, q.qtype, q.qclass) for q in msg.questions)
        return header + questions + b"".join(answers)

    return handle


def test_forwards_single_question_and_preserves_answer():
    domain = "forward-one.example.com"
    ip_bytes = _random_ipv4()
    ttl = random.randint(30, 300)
    records = {domain: (ip_bytes, ttl)}

    with mock_resolver(_make_upstream_handler(records)) as (resolver_port, received):
        with server("--resolver", f"127.0.0.1:{resolver_port}", port=PORT, udp=True) as prog:
            packet_id = random.randint(1, 65535)
            query = build_query([domain], packet_id=packet_id, opcode=0, rd=1)
            raw = udp_query(PORT, query, logs=prog.logs)
            msg = parse_message(raw, logs=prog.logs)
            logs = prog.logs()

            expect_eq(len(received), 1, "number of queries sent to upstream resolver", logs=logs)
            expect_eq(received[0].header.qdcount, 1, "upstream query QDCOUNT", logs=logs)
            expect_eq(received[0].questions[0].name, domain, "upstream question name", logs=logs)

            expect_eq(msg.header.id, packet_id, "response ID", logs=logs)
            expect_eq(msg.header.qr, 1, "QR flag", logs=logs)
            expect_eq(msg.header.rd, 1, "RD flag", logs=logs)
            expect_eq(msg.header.rcode, 0, "RCODE", logs=logs)
            expect_eq(msg.header.qdcount, 1, "response QDCOUNT", logs=logs)
            expect_eq(msg.header.ancount, 1, "response ANCOUNT", logs=logs)
            ans = msg.answers[0]
            expect_eq(ans.name, domain, "answer name", logs=logs)
            expect_eq(ans.ttl, ttl, "answer TTL from upstream", logs=logs)
            expect_eq(ans.rdata, ip_bytes, "answer IPv4 bytes from upstream", logs=logs)


def test_splits_compressed_multi_question_packet_and_merges_answers():
    d1 = "abc.longassdomainname.com"
    d2 = "def.longassdomainname.com"
    records = {
        d1: (_random_ipv4(), random.randint(30, 300)),
        d2: (_random_ipv4(), random.randint(30, 300)),
    }
    packet_id = random.randint(1, 65535)
    header = build_header(packet_id, qr=0, opcode=0, rd=1, qdcount=2)
    q1 = encode_labels(d1) + struct.pack("!HH", DNS_TYPE_A, DNS_CLASS_IN)
    q2 = b"\x03def" + build_pointer(HEADER_SIZE + len(b"\x03abc")) + struct.pack("!HH", DNS_TYPE_A, DNS_CLASS_IN)
    query = header + q1 + q2

    with mock_resolver(_make_upstream_handler(records)) as (resolver_port, received):
        with server("--resolver", f"127.0.0.1:{resolver_port}", port=PORT, udp=True) as prog:
            raw = udp_query(PORT, query, logs=prog.logs)
            msg = parse_message(raw, logs=prog.logs)
            logs = prog.logs()

            expect_eq(len(received), 2, "number of split queries sent to upstream resolver", logs=logs)
            for idx, req in enumerate(received, start=1):
                expect_eq(req.header.qdcount, 1, f"upstream query {idx} QDCOUNT (must split questions)", logs=logs)
            expect_eq([r.questions[0].name for r in received], [d1, d2], "upstream question names", logs=logs)

            expect_eq(msg.header.id, packet_id, "merged response ID", logs=logs)
            expect_eq(msg.header.qr, 1, "QR flag", logs=logs)
            expect_eq(msg.header.opcode, 0, "OPCODE", logs=logs)
            expect_eq(msg.header.rd, 1, "RD flag", logs=logs)
            expect_eq(msg.header.rcode, 0, "RCODE", logs=logs)
            expect_eq(msg.header.qdcount, 2, "merged QDCOUNT", logs=logs)
            expect_eq(msg.header.ancount, 2, "merged ANCOUNT", logs=logs)
            expect_eq([q.name for q in msg.questions], [d1, d2], "merged question names", logs=logs)
            expect_eq([a.name for a in msg.answers], [d1, d2], "merged answer names", logs=logs)

            by_name = {a.name: a for a in msg.answers}
            for domain, (expected_ip, expected_ttl) in records.items():
                expect_eq(by_name[domain].ttl, expected_ttl, f"TTL for {domain}", logs=logs)
                expect_eq(by_name[domain].rdata, expected_ip, f"IPv4 RDATA for {domain}", logs=logs)


def test_forwarding_preserves_rcode_4_for_nonzero_opcode():
    records = {"example.com": (_random_ipv4(), 60)}
    with mock_resolver(_make_upstream_handler(records)) as (resolver_port, _received):
        with server("--resolver", f"127.0.0.1:{resolver_port}", port=PORT, udp=True) as prog:
            packet_id = random.randint(1, 65535)
            query = build_query(["example.com"], packet_id=packet_id, opcode=2, rd=1)
            raw = udp_query(PORT, query, logs=prog.logs)
            msg = parse_message(raw, logs=prog.logs)
            logs = prog.logs()
            expect_eq(msg.header.id, packet_id, "header ID", logs=logs)
            expect_eq(msg.header.qr, 1, "QR flag", logs=logs)
            expect_eq(msg.header.opcode, 2, "OPCODE", logs=logs)
            expect_eq(msg.header.rd, 1, "RD flag", logs=logs)
            expect_eq(msg.header.rcode, 4, "RCODE (Not Implemented)", logs=logs)
