"""Stage 3 — Parse Correlation ID: echo back the client's correlation_id."""
import random
import struct

from harness import server, connect, expect_eq
from kafka_helpers import PORT, build_api_versions_request, send_and_recv


def test_echoes_parsed_correlation_id():
    with server(port=PORT) as prog:
        for corr in (random.randint(1, 100000), random.randint(100001, 999999)):
            with connect(PORT) as sock:
                frame = send_and_recv(sock, build_api_versions_request(corr), logs=prog.logs)
                (got_corr,) = struct.unpack_from(">i", frame, 0)
                expect_eq(got_corr, corr, "correlation_id", logs=prog.logs())
