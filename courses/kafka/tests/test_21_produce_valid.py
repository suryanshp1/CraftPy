"""Stage 21 — Produce response for a valid topic and partition."""
import random
import uuid

from harness import server, connect, expect_eq
from kafka_helpers import (
    PORT,
    ERR_NONE,
    PartitionFixture,
    TopicFixture,
    build_produce_request,
    create_kraft_cluster,
    encode_record,
    encode_record_batch,
    parse_produce_response,
    send_and_recv,
)


def test_produce_valid_topic_and_partition(tmp_path):
    topic = TopicFixture(
        name="clicks",
        topic_id=uuid.uuid4().bytes,
        partitions=[PartitionFixture(partition_id=0)],
    )
    _log_dir, props = create_kraft_cluster(tmp_path, [topic])
    batch = encode_record_batch([encode_record(b"click-1")])

    with server(str(props), port=PORT) as prog:
        corr = random.randint(1, 500000)
        with connect(PORT) as sock:
            req = build_produce_request(corr, [("clicks", [(0, batch)])])
            frame = send_and_recv(sock, req, logs=prog.logs)
            got_corr, responses = parse_produce_response(frame, logs=prog.logs)
            expect_eq(got_corr, corr, "correlation_id", logs=prog.logs())
            expect_eq(len(responses), 1, "responses count", logs=prog.logs())
            expect_eq(responses[0]["name"], "clicks", "topic name", logs=prog.logs())
            p = responses[0]["partitions"][0]
            expect_eq(p["index"], 0, "partition index", logs=prog.logs())
            expect_eq(p["error_code"], ERR_NONE, "error_code", logs=prog.logs())
            expect_eq(p["base_offset"], 0, "base_offset", logs=prog.logs())
            expect_eq(p["log_append_time_ms"], -1, "log_append_time_ms", logs=prog.logs())
            expect_eq(p["log_start_offset"], 0, "log_start_offset", logs=prog.logs())
