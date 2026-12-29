"""Stage 12 — DescribeTopicPartitions for multiple topics (sorted alphabetically)."""
import random
import uuid

from harness import server, connect, expect_eq
from kafka_helpers import (
    PORT,
    ERR_NONE,
    ERR_UNKNOWN_TOPIC_OR_PARTITION,
    ZERO_UUID,
    PartitionFixture,
    TopicFixture,
    build_describe_topic_partitions_request,
    create_kraft_cluster,
    parse_describe_topic_partitions_response,
    send_and_recv,
)


def test_describe_multiple_topics_sorted(tmp_path):
    t_alpha = TopicFixture(
        name="alpha",
        topic_id=uuid.uuid4().bytes,
        partitions=[PartitionFixture(partition_id=0, leader_id=1)],
    )
    t_zeta = TopicFixture(
        name="zeta",
        topic_id=uuid.uuid4().bytes,
        partitions=[PartitionFixture(partition_id=0, leader_id=2), PartitionFixture(partition_id=1, leader_id=1)],
    )
    _log_dir, props = create_kraft_cluster(tmp_path, [t_alpha, t_zeta])
    with server(str(props), port=PORT) as prog:
        corr = random.randint(1, 500000)
        with connect(PORT) as sock:
            # Request out of alphabetical order, including one unknown topic.
            req = build_describe_topic_partitions_request(corr, ["zeta", "missing", "alpha"])
            frame = send_and_recv(sock, req, logs=prog.logs)
            got_corr, topics = parse_describe_topic_partitions_response(frame, logs=prog.logs)
            expect_eq(got_corr, corr, "correlation_id", logs=prog.logs())
            expect_eq([t["name"] for t in topics], ["alpha", "missing", "zeta"], "sorted topic names", logs=prog.logs())

            expect_eq(topics[0]["error_code"], ERR_NONE, "alpha error_code", logs=prog.logs())
            expect_eq(topics[0]["topic_id"], t_alpha.topic_id, "alpha topic_id", logs=prog.logs())
            expect_eq(len(topics[0]["partitions"]), 1, "alpha partitions", logs=prog.logs())

            expect_eq(topics[1]["error_code"], ERR_UNKNOWN_TOPIC_OR_PARTITION, "missing error_code", logs=prog.logs())
            expect_eq(topics[1]["topic_id"], ZERO_UUID, "missing topic_id", logs=prog.logs())

            expect_eq(topics[2]["error_code"], ERR_NONE, "zeta error_code", logs=prog.logs())
            expect_eq(topics[2]["topic_id"], t_zeta.topic_id, "zeta topic_id", logs=prog.logs())
            expect_eq(len(topics[2]["partitions"]), 2, "zeta partitions", logs=prog.logs())
