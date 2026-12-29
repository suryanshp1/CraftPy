"""Stage 15 — Fetch with an unknown topic_id: return UNKNOWN_TOPIC_ID (100)."""
import random
import uuid

from harness import server, connect, expect_eq
from kafka_helpers import (
    PORT,
    ERR_NONE,
    ERR_UNKNOWN_TOPIC_ID,
    build_fetch_request,
    create_kraft_cluster,
    parse_fetch_response,
    send_and_recv,
)


def test_fetch_unknown_topic_id(tmp_path):
    _log_dir, props = create_kraft_cluster(tmp_path, [])
    unknown_id = uuid.uuid4().bytes
    with server(str(props), port=PORT) as prog:
        corr = random.randint(1, 500000)
        with connect(PORT) as sock:
            frame = send_and_recv(sock, build_fetch_request(corr, [(unknown_id, [0])]), logs=prog.logs)
            got_corr, top_err, _sid, responses = parse_fetch_response(frame, logs=prog.logs)
            expect_eq(got_corr, corr, "correlation_id", logs=prog.logs())
            expect_eq(top_err, ERR_NONE, "top-level error_code", logs=prog.logs())
            expect_eq(len(responses), 1, "responses count", logs=prog.logs())
            expect_eq(responses[0]["topic_id"], unknown_id, "response topic_id", logs=prog.logs())
            expect_eq(len(responses[0]["partitions"]), 1, "partitions count", logs=prog.logs())
            p = responses[0]["partitions"][0]
            expect_eq(p["partition_index"], 0, "partition_index", logs=prog.logs())
            expect_eq(p["error_code"], ERR_UNKNOWN_TOPIC_ID, "partition error_code", logs=prog.logs())
