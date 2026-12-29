"""Stage 2 — Write header section: respond with a valid 12-byte RFC 1035 DNS header."""
from harness import expect_eq, server, udp_query
from dns_helpers import PORT, build_query, parse_header


def test_valid_header_fields():
    query = build_query(["example.com"], packet_id=1234, opcode=0, rd=0)
    with server(port=PORT, udp=True) as prog:
        raw = udp_query(PORT, query, logs=prog.logs)
        header = parse_header(raw, logs=prog.logs)
        logs = prog.logs()
        expect_eq(header.id, 1234, "header ID", logs=logs)
        expect_eq(header.qr, 1, "QR flag (1 = response)", logs=logs)
        expect_eq(header.opcode, 0, "OPCODE", logs=logs)
        expect_eq(header.aa, 0, "AA flag", logs=logs)
        expect_eq(header.tc, 0, "TC flag", logs=logs)
        expect_eq(header.rd, 0, "RD flag", logs=logs)
        expect_eq(header.ra, 0, "RA flag", logs=logs)
        expect_eq(header.z, 0, "Z reserved bits", logs=logs)
        expect_eq(header.rcode, 0, "RCODE", logs=logs)
        expect_eq(header.nscount, 0, "NSCOUNT", logs=logs)
        expect_eq(header.arcount, 0, "ARCOUNT", logs=logs)
