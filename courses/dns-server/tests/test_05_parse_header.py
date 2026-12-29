"""Stage 5 — Parse header section: mirror ID, OPCODE, RD and set RCODE=4 for non-zero OPCODE."""
import random

from harness import expect_eq, server, udp_query
from dns_helpers import PORT, build_query, parse_header


def test_echoes_id_opcode_rd_and_sets_rcode():
    cases = [
        (random.randint(1, 65535), 0, 1, 0),
        (random.randint(1, 65535), 0, 0, 0),
        (random.randint(1, 65535), 1, 0, 4),
        (random.randint(1, 65535), 2, 1, 4),
        (random.randint(1, 65535), random.randint(3, 15), 1, 4),
    ]
    with server(port=PORT, udp=True) as prog:
        for packet_id, opcode, rd, expected_rcode in cases:
            query = build_query(["example.com"], packet_id=packet_id, opcode=opcode, rd=rd)
            raw = udp_query(PORT, query, logs=prog.logs)
            h = parse_header(raw, logs=prog.logs)
            logs = prog.logs()
            label = f"(sent id={packet_id}, opcode={opcode}, rd={rd})"
            expect_eq(h.id, packet_id, f"header ID {label}", logs=logs)
            expect_eq(h.qr, 1, f"QR flag {label}", logs=logs)
            expect_eq(h.opcode, opcode, f"OPCODE {label}", logs=logs)
            expect_eq(h.aa, 0, f"AA flag {label}", logs=logs)
            expect_eq(h.tc, 0, f"TC flag {label}", logs=logs)
            expect_eq(h.rd, rd, f"RD flag {label}", logs=logs)
            expect_eq(h.ra, 0, f"RA flag {label}", logs=logs)
            expect_eq(h.z, 0, f"Z bits {label}", logs=logs)
            expect_eq(h.rcode, expected_rcode, f"RCODE {label}", logs=logs)
            expect_eq(h.nscount, 0, f"NSCOUNT {label}", logs=logs)
            expect_eq(h.arcount, 0, f"ARCOUNT {label}", logs=logs)
