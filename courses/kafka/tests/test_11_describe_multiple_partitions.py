"""Stage 11 — DescribeTopicPartitions for a topic with multiple partitions."""
import random
import uuid

from harness import server, connect, expect_eq
from kafka_helpers import (
    PORT,
    ERR_NONE,
    PartitionFixture,
    TopicFixture,
    build_describe_topic_partitions_request,
    create_kraft_cluster,
    parse_describe_topic_partitions_response,
    send_and_recv,
)


def test_describe_multiple_partitions(tmp_path):
    tid = uuid.uuid4().bytes
    topic = TopicFixture(
        name="events",
        topic_id=tid,
        partitions=[
            PartitionFixture(partition_id=0, leader_id=1, leader_epoch=0, replicas=[1], isr=[1]),
            PartitionFixture(partition_id=1, leader_id=2, leader_epoch=1, replicas=[2, 1], isr=[2, 1]),
            PartitionFixture(partition_id=2, leader_id=3, leader_epoch=4, replicas=[3], isr=[3]),
        ],
    )
    _log_dir, props = create_kraft_cluster(tmp_path, [topic])
    with server(str(props), port=PORT) as prog:
        corr = random.randint(1, 500000)
        with connect(PORT) as sock:
            frame = send_and_recv(sock, build_describe_topic_partitions_request(corr, ["events"]), logs=prog.logs)
            got_corr, topics = parse_describe_topic_partitions_response(frame, logs=prog.logs)
            expect_eq(got_corr, corr, "correlation_id", logs=prog.logs())
            expect_eq(len(topics), 1, "topic count", logs=prog.logs())
            t = topics[0]
            expect_eq(t["error_code"], ERR_NONE, "topic error_code", logs=prog.logs())
            expect_eq(t["topic_id"], tid, "topic_id", logs=prog.logs())
            expect_eq([p["partition_index"] for p in t["partitions"]], [0, 1, 2], "partition indices", logs=prog.logs())
            expect_eq([p["leader_id"] for p in t["partitions"]], [1, 2, 3], "leader IDs", logs=prog.logs())
            expect_eq([p["leader_epoch"] for p in t["partitions"]], [0, 1, 4], "leader epochs", logs=prog.logs())
