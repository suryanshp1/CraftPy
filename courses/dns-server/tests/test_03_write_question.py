"""Stage 3 — Write question section: include the DNS question section in the response."""
from harness import expect_eq, server, udp_query
from dns_helpers import DNS_CLASS_IN, DNS_TYPE_A, PORT, build_query, parse_message


def test_question_section_matches_example_com():
    query = build_query(["example.com"], packet_id=1234, opcode=0, rd=0)
    with server(port=PORT, udp=True) as prog:
        raw = udp_query(PORT, query, logs=prog.logs)
        msg = parse_message(raw, logs=prog.logs)
        logs = prog.logs()
        expect_eq(msg.header.id, 1234, "header ID", logs=logs)
        expect_eq(msg.header.qr, 1, "QR flag", logs=logs)
        expect_eq(msg.header.qdcount, 1, "QDCOUNT", logs=logs)
        expect_eq(len(msg.questions), 1, "number of parsed questions", logs=logs)
        q = msg.questions[0]
        expect_eq(q.name, "example.com", "question domain name", logs=logs)
        expect_eq(q.qtype, DNS_TYPE_A, "question type (A = 1)", logs=logs)
        expect_eq(q.qclass, DNS_CLASS_IN, "question class (IN = 1)", logs=logs)
