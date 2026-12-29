"""Stage 2 — Send Correlation ID: reply with message_size and correlation_id 7."""
import struct

from harness import server, connect, expect_eq
from kafka_helpers import PORT, build_api_versions_request, send_and_recv


def test_sends_correlation_id():
    with server(port=PORT) as prog:
        with connect(PORT) as sock:
            frame = send_and_recv(sock, build_api_versions_request(7), logs=prog.logs)
            (corr_id,) = struct.unpack_from(">i", frame, 0)
            expect_eq(corr_id, 7, "correlation_id", logs=prog.logs())
