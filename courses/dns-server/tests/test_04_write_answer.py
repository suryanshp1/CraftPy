"""Stage 4 — Write answer section: include an A-record answer for example.com."""
from harness import check, expect_eq, server, udp_query
from dns_helpers import DNS_CLASS_IN, DNS_TYPE_A, PORT, build_query, parse_message


def test_answer_section_returns_ipv4_a_record():
    query = build_query(["example.com"], packet_id=1234, opcode=0, rd=0)
    with server(port=PORT, udp=True) as prog:
        raw = udp_query(PORT, query, logs=prog.logs)
        msg = parse_message(raw, logs=prog.logs)
        logs = prog.logs()
        expect_eq(msg.header.qr, 1, "QR flag", logs=logs)
        expect_eq(msg.header.qdcount, 1, "QDCOUNT", logs=logs)
        expect_eq(msg.header.ancount, 1, "ANCOUNT", logs=logs)
        expect_eq(msg.questions[0].name, "example.com", "question name", logs=logs)
        expect_eq(len(msg.answers), 1, "number of parsed answers", logs=logs)

        ans = msg.answers[0]
        expect_eq(ans.name, "example.com", "answer domain name", logs=logs)
        expect_eq(ans.rtype, DNS_TYPE_A, "answer type (A = 1)", logs=logs)
        expect_eq(ans.rclass, DNS_CLASS_IN, "answer class (IN = 1)", logs=logs)
        check(ans.ttl > 0, f"Expected a positive TTL, got {ans.ttl}", logs=logs)
        expect_eq(len(ans.rdata), 4, "A record RDATA length (IPv4 = 4 bytes)", logs=logs)
        expect_eq(msg.end_offset, len(raw), "packet length (unexpected trailing bytes)", logs=logs)
