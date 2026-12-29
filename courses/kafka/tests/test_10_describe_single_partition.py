"""Stage 10 — DescribeTopicPartitions for a topic with a single partition."""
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


def test_describe_single_partition_topic(tmp_path):
    tid = uuid.uuid4().bytes
    topic = TopicFixture(
        name="orders",
        topic_id=tid,
        partitions=[PartitionFixture(partition_id=0, leader_id=1, leader_epoch=2, replicas=[1, 2], isr=[1])],
    )
    _log_dir, props = create_kraft_cluster(tmp_path, [topic])
    with server(str(props), port=PORT) as prog:
        corr = random.randint(1, 500000)
        with connect(PORT) as sock:
            frame = send_and_recv(sock, build_describe_topic_partitions_request(corr, ["orders"]), logs=prog.logs)
            got_corr, topics = parse_describe_topic_partitions_response(frame, logs=prog.logs)
            expect_eq(got_corr, corr, "correlation_id", logs=prog.logs())
            expect_eq(len(topics), 1, "number of topics", logs=prog.logs())
            t = topics[0]
            expect_eq(t["error_code"], ERR_NONE, "topic error_code", logs=prog.logs())
            expect_eq(t["name"], "orders", "topic name", logs=prog.logs())
            expect_eq(t["topic_id"], tid, "topic_id", logs=prog.logs())
            expect_eq(len(t["partitions"]), 1, "partition count", logs=prog.logs())
            p = t["partitions"][0]
            expect_eq(p["error_code"], ERR_NONE, "partition error_code", logs=prog.logs())
            expect_eq(p["partition_index"], 0, "partition_index", logs=prog.logs())
            expect_eq(p["leader_id"], 1, "leader_id", logs=prog.logs())
            expect_eq(p["leader_epoch"], 2, "leader_epoch", logs=prog.logs())
            expect_eq(p["replicas"], [1, 2], "replicas", logs=prog.logs())
            expect_eq(p["isr"], [1], "isr", logs=prog.logs())
