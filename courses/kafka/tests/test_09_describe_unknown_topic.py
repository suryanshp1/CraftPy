"""Stage 9 — DescribeTopicPartitions for an unknown topic."""
import random

from harness import server, connect, expect_eq
from kafka_helpers import (
    PORT,
    ZERO_UUID,
    ERR_UNKNOWN_TOPIC_OR_PARTITION,
    build_describe_topic_partitions_request,
    create_kraft_cluster,
    parse_describe_topic_partitions_response,
    send_and_recv,
)


def test_describe_unknown_topic(tmp_path):
    _log_dir, props = create_kraft_cluster(tmp_path, [])
    with server(str(props), port=PORT) as prog:
        corr = random.randint(1, 500000)
        with connect(PORT) as sock:
            req = build_describe_topic_partitions_request(corr, ["unknown-topic-xyz"])
            frame = send_and_recv(sock, req, logs=prog.logs)
            got_corr, topics = parse_describe_topic_partitions_response(frame, logs=prog.logs)
            expect_eq(got_corr, corr, "correlation_id", logs=prog.logs())
            expect_eq(len(topics), 1, "number of topics", logs=prog.logs())
            t = topics[0]
            expect_eq(t["error_code"], ERR_UNKNOWN_TOPIC_OR_PARTITION, "topic error_code", logs=prog.logs())
            expect_eq(t["name"], "unknown-topic-xyz", "topic name", logs=prog.logs())
            expect_eq(t["topic_id"], ZERO_UUID, "topic_id for unknown topic", logs=prog.logs())
            expect_eq(t["partitions"], [], "partitions for unknown topic", logs=prog.logs())
