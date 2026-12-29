"""Stage 1 — Setup UDP server: bind to 127.0.0.1:2053 and reply to a UDP packet."""
from harness import server, udp_query
from dns_helpers import PORT, build_query


def test_responds_to_udp_packet():
    query = build_query(["example.com"], packet_id=1234)
    with server(port=PORT, udp=True) as prog:
        response = udp_query(PORT, query, logs=prog.logs)
        assert isinstance(response, bytes)
