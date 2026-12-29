"""Stage 19 — Include Produce (key 0, v0..v11) in ApiVersions."""
import random

from harness import server, connect, expect_eq, check
from kafka_helpers import (
    PORT,
    API_PRODUCE,
    ERR_NONE,
    build_api_versions_request,
    parse_api_versions_response,
    send_and_recv,
)


def test_api_versions_includes_produce():
    with server(port=PORT) as prog:
        corr = random.randint(1, 500000)
        with connect(PORT) as sock:
            frame = send_and_recv(sock, build_api_versions_request(corr, api_version=4), logs=prog.logs)
            got_corr, err_code, apis = parse_api_versions_response(frame, logs=prog.logs)
            expect_eq(got_corr, corr, "correlation_id", logs=prog.logs())
            expect_eq(err_code, ERR_NONE, "error_code", logs=prog.logs())
            check(API_PRODUCE in apis, f"Expected Produce (key 0) in ApiVersions response, got {apis}", logs=prog.logs())
            min_v, max_v = apis[API_PRODUCE]
            expect_eq(min_v, 0, "Produce min_version", logs=prog.logs())
            check(max_v >= 11, f"Expected Produce max_version >= 11, got {max_v}", logs=prog.logs())
