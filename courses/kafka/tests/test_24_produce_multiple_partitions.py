"""Stage 24 — Produce to multiple partitions in a single request."""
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
    decode_record_batches,
    encode_record,
    encode_record_batch,
    parse_produce_response,
    send_and_recv,
)


def test_produce_multiple_partitions(tmp_path):
    topic = TopicFixture(
        name="metrics",
        topic_id=uuid.uuid4().bytes,
        partitions=[PartitionFixture(partition_id=0), PartitionFixture(partition_id=1)],
    )
    log_dir, props = create_kraft_cluster(tmp_path, [topic])
    b0 = encode_record_batch([encode_record(b"cpu=0.4", key=b"host-a")])
    b1 = encode_record_batch([encode_record(b"mem=0.7", key=b"host-b")])

    with server(str(props), port=PORT) as prog:
        corr = random.randint(1, 500000)
        with connect(PORT) as sock:
            req = build_produce_request(corr, [("metrics", [(0, b0), (1, b1)])])
            frame = send_and_recv(sock, req, logs=prog.logs)
            got_corr, responses = parse_produce_response(frame, logs=prog.logs)
            expect_eq(got_corr, corr, "correlation_id", logs=prog.logs())
            parts = responses[0]["partitions"]
            expect_eq([p["index"] for p in parts], [0, 1], "partition indices", logs=prog.logs())
            expect_eq([p["error_code"] for p in parts], [ERR_NONE, ERR_NONE], "error codes", logs=prog.logs())

    expect_eq(decode_record_batches((log_dir / "metrics-0" / "00000000000000000000.log").read_bytes()), [[(b"host-a", b"cpu=0.4")]])
    expect_eq(decode_record_batches((log_dir / "metrics-1" / "00000000000000000000.log").read_bytes()), [[(b"host-b", b"mem=0.7")]])
