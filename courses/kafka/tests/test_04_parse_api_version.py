"""Stage 4 — Parse API Version: return UNSUPPORTED_VERSION (35) for invalid versions."""
import random
import struct

from harness import server, connect, expect_eq
from kafka_helpers import (
    PORT,
    ERR_NONE,
    ERR_UNSUPPORTED_VERSION,
    build_api_versions_request,
    send_and_recv,
)


def test_rejects_unsupported_api_version():
    with server(port=PORT) as prog:
        corr = random.randint(1, 500000)
        with connect(PORT) as sock:
            frame = send_and_recv(sock, build_api_versions_request(corr, api_version=99), logs=prog.logs)
            got_corr, err_code = struct.unpack_from(">ih", frame, 0)
            expect_eq(got_corr, corr, "correlation_id", logs=prog.logs())
            expect_eq(err_code, ERR_UNSUPPORTED_VERSION, "error_code for api_version=99", logs=prog.logs())

        corr_ok = random.randint(1, 500000)
        with connect(PORT) as sock:
            frame = send_and_recv(sock, build_api_versions_request(corr_ok, api_version=4), logs=prog.logs)
            got_corr, err_code = struct.unpack_from(">ih", frame, 0)
            expect_eq(got_corr, corr_ok, "correlation_id", logs=prog.logs())
            expect_eq(err_code, ERR_NONE, "error_code for api_version=4", logs=prog.logs())
