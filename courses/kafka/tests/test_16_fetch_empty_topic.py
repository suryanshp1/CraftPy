"""Stage 16 — Fetch with an empty topic: return error_code 0 and empty records."""
import random
import uuid

from harness import server, connect, expect_eq
from kafka_helpers import (
    PORT,
    ERR_NONE,
    PartitionFixture,
    TopicFixture,
    build_fetch_request,
    create_kraft_cluster,
    parse_fetch_response,
    send_and_recv,
)


def test_fetch_empty_topic(tmp_path):
    tid = uuid.uuid4().bytes
    topic = TopicFixture(name="empty-topic", topic_id=tid, partitions=[PartitionFixture(partition_id=0)])
    _log_dir, props = create_kraft_cluster(tmp_path, [topic])
    with server(str(props), port=PORT) as prog:
        corr = random.randint(1, 500000)
        with connect(PORT) as sock:
            frame = send_and_recv(sock, build_fetch_request(corr, [(tid, [0])]), logs=prog.logs)
            got_corr, top_err, _sid, responses = parse_fetch_response(frame, logs=prog.logs)
            expect_eq(got_corr, corr, "correlation_id", logs=prog.logs())
            expect_eq(top_err, ERR_NONE, "top-level error_code", logs=prog.logs())
            expect_eq(len(responses), 1, "responses count", logs=prog.logs())
            expect_eq(responses[0]["topic_id"], tid, "response topic_id", logs=prog.logs())
            p = responses[0]["partitions"][0]
            expect_eq(p["partition_index"], 0, "partition_index", logs=prog.logs())
            expect_eq(p["error_code"], ERR_NONE, "partition error_code", logs=prog.logs())
            expect_eq(p["records"], b"", "records bytes for empty topic", logs=prog.logs())
