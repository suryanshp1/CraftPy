"""Stage 7 — Concurrent requests: serve multiple clients connected at the same time."""
import random

from harness import server, connect, expect_eq
from kafka_helpers import (
    PORT,
    ERR_NONE,
    build_api_versions_request,
    parse_api_versions_response,
    send_and_recv,
)


def test_handles_concurrent_clients():
    with server(port=PORT) as prog:
        # Open all sockets first, then send in reverse order so a single-threaded broker hangs.
        socks = [connect(PORT) for _ in range(4)]
        try:
            for s in reversed(socks):
                corr = random.randint(1, 1000000)
                frame = send_and_recv(s, build_api_versions_request(corr, api_version=4), logs=prog.logs, timeout=3)
                got_corr, err_code, _apis = parse_api_versions_response(frame, logs=prog.logs)
                expect_eq(got_corr, corr, "correlation_id", logs=prog.logs())
                expect_eq(err_code, ERR_NONE, "error_code", logs=prog.logs())
        finally:
            for s in socks:
                s.close()

        # Verify broker still accepts new clients afterwards.
        with connect(PORT) as s:
            corr = random.randint(1, 1000000)
            frame = send_and_recv(s, build_api_versions_request(corr, api_version=4), logs=prog.logs)
            got_corr, err_code, _apis = parse_api_versions_response(frame, logs=prog.logs)
            expect_eq(got_corr, corr, "correlation_id", logs=prog.logs())
            expect_eq(err_code, ERR_NONE, "error_code", logs=prog.logs())
