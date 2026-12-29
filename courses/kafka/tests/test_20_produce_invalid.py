"""Stage 20 — Produce to an invalid topic or partition returns error_code 3."""
import random
import uuid

from harness import server, connect, expect_eq
from kafka_helpers import (
    PORT,
    ERR_UNKNOWN_TOPIC_OR_PARTITION,
    PartitionFixture,
    TopicFixture,
    build_produce_request,
    create_kraft_cluster,
    encode_record,
    encode_record_batch,
    parse_produce_response,
    send_and_recv,
)


def test_produce_invalid_topic_and_partition(tmp_path):
    topic = TopicFixture(
        name="logs",
        topic_id=uuid.uuid4().bytes,
        partitions=[PartitionFixture(partition_id=0)],
    )
    _log_dir, props = create_kraft_cluster(tmp_path, [topic])
    batch = encode_record_batch([encode_record(b"x")])

    with server(str(props), port=PORT) as prog:
        corr = random.randint(1, 500000)
        with connect(PORT) as sock:
            # Unknown topic
            req = build_produce_request(corr, [("no-such-topic", [(0, batch)])])
            frame = send_and_recv(sock, req, logs=prog.logs)
            got_corr, responses = parse_produce_response(frame, logs=prog.logs)
            expect_eq(got_corr, corr, "correlation_id", logs=prog.logs())
            p = responses[0]["partitions"][0]
            expect_eq(p["error_code"], ERR_UNKNOWN_TOPIC_OR_PARTITION, "unknown topic error_code", logs=prog.logs())
            expect_eq(p["base_offset"], -1, "unknown topic base_offset", logs=prog.logs())
            expect_eq(p["log_start_offset"], -1, "unknown topic log_start_offset", logs=prog.logs())

            # Known topic, unknown partition
            corr2 = random.randint(1, 500000)
            req2 = build_produce_request(corr2, [("logs", [(9, batch)])])
            frame2 = send_and_recv(sock, req2, logs=prog.logs)
            got_corr2, responses2 = parse_produce_response(frame2, logs=prog.logs)
            expect_eq(got_corr2, corr2, "correlation_id", logs=prog.logs())
            p2 = responses2[0]["partitions"][0]
            expect_eq(p2["error_code"], ERR_UNKNOWN_TOPIC_OR_PARTITION, "unknown partition error_code", logs=prog.logs())
            expect_eq(p2["base_offset"], -1, "unknown partition base_offset", logs=prog.logs())
            expect_eq(p2["log_start_offset"], -1, "unknown partition log_start_offset", logs=prog.logs())
