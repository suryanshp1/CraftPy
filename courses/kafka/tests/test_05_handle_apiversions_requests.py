"""Stage 5 — Handle ApiVersions requests: return full ApiVersions v4 response."""
import random

from harness import server, connect, expect_eq, check
from kafka_helpers import (
    PORT,
    API_API_VERSIONS,
    ERR_NONE,
    build_api_versions_request,
    parse_api_versions_response,
    send_and_recv,
)


def test_api_versions_includes_api_key_18():
    with server(port=PORT) as prog:
        corr = random.randint(1, 500000)
        with connect(PORT) as sock:
            frame = send_and_recv(sock, build_api_versions_request(corr, api_version=4), logs=prog.logs)
            got_corr, err_code, apis = parse_api_versions_response(frame, logs=prog.logs)
            expect_eq(got_corr, corr, "correlation_id", logs=prog.logs())
            expect_eq(err_code, ERR_NONE, "error_code", logs=prog.logs())
            check(API_API_VERSIONS in apis, f"Expected ApiVersions (key 18) in response, got {apis}", logs=prog.logs())
            min_v, max_v = apis[API_API_VERSIONS]
            expect_eq(min_v, 0, "ApiVersions min_version", logs=prog.logs())
            check(max_v >= 4, f"Expected ApiVersions max_version >= 4, got {max_v}", logs=prog.logs())
