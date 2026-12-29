"""Stage 6 — Parse question section: echo and answer arbitrary requested domain names."""
import random

from harness import expect_eq, server, udp_query
from dns_helpers import DNS_CLASS_IN, DNS_TYPE_A, PORT, build_query, parse_message


def test_dynamic_domain_names():
    domains = [
        "abc.longassdomainname.com",
        f"host-{random.randint(1000, 9999)}.example.org",
    ]
    with server(port=PORT, udp=True) as prog:
        for domain in domains:
            packet_id = random.randint(1, 65535)
            query = build_query([domain], packet_id=packet_id, opcode=0, rd=1)
            raw = udp_query(PORT, query, logs=prog.logs)
            msg = parse_message(raw, logs=prog.logs)
            logs = prog.logs()

            expect_eq(msg.header.id, packet_id, "header ID", logs=logs)
            expect_eq(msg.header.qr, 1, "QR flag", logs=logs)
            expect_eq(msg.header.rd, 1, "RD flag", logs=logs)
            expect_eq(msg.header.rcode, 0, "RCODE", logs=logs)
            expect_eq(msg.header.qdcount, 1, "QDCOUNT", logs=logs)
            expect_eq(msg.header.ancount, 1, "ANCOUNT", logs=logs)

            q = msg.questions[0]
            expect_eq(q.name, domain, "question name", logs=logs)
            expect_eq(q.qtype, DNS_TYPE_A, "question type", logs=logs)
            expect_eq(q.qclass, DNS_CLASS_IN, "question class", logs=logs)

            a = msg.answers[0]
            expect_eq(a.name, domain, "answer name", logs=logs)
            expect_eq(a.rtype, DNS_TYPE_A, "answer type", logs=logs)
            expect_eq(a.rclass, DNS_CLASS_IN, "answer class", logs=logs)
            expect_eq(len(a.rdata), 4, "answer RDATA length", logs=logs)
