"""Stage 14 — Fetch with no topics: return empty responses array and error_code 0."""
import random

from harness import server, connect, expect_eq
from kafka_helpers import (
    PORT,
    ERR_NONE,
    build_fetch_request,
    create_kraft_cluster,
    parse_fetch_response,
    send_and_recv,
)


def test_fetch_with_no_topics(tmp_path):
    _log_dir, props = create_kraft_cluster(tmp_path, [])
    with server(str(props), port=PORT) as prog:
        corr = random.randint(1, 500000)
        with connect(PORT) as sock:
            frame = send_and_recv(sock, build_fetch_request(corr, []), logs=prog.logs)
            got_corr, top_err, session_id, responses = parse_fetch_response(frame, logs=prog.logs)
            expect_eq(got_corr, corr, "correlation_id", logs=prog.logs())
            expect_eq(top_err, ERR_NONE, "top-level error_code", logs=prog.logs())
            expect_eq(session_id, 0, "session_id", logs=prog.logs())
            expect_eq(responses, [], "responses", logs=prog.logs())
