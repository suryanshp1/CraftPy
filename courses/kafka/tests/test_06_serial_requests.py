"""Stage 6 — Serial requests: handle multiple sequential requests on one TCP connection."""
import random

from harness import server, connect, expect_eq
from kafka_helpers import (
    PORT,
    ERR_NONE,
    build_api_versions_request,
    parse_api_versions_response,
    send_and_recv,
)


def test_handles_serial_requests_on_single_connection():
    with server(port=PORT) as prog:
        with connect(PORT) as sock:
            for _ in range(5):
                corr = random.randint(1, 1000000)
                frame = send_and_recv(sock, build_api_versions_request(corr, api_version=4), logs=prog.logs)
                got_corr, err_code, _apis = parse_api_versions_response(frame, logs=prog.logs)
                expect_eq(got_corr, corr, "correlation_id", logs=prog.logs())
                expect_eq(err_code, ERR_NONE, "error_code", logs=prog.logs())
