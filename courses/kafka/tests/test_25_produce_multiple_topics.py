"""Stage 25 — Produce to multiple partitions of multiple topics in one request."""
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


def test_produce_multiple_partitions_and_topics(tmp_path):
    t1 = TopicFixture(
        name="payments",
        topic_id=uuid.uuid4().bytes,
        partitions=[PartitionFixture(partition_id=0), PartitionFixture(partition_id=1)],
    )
    t2 = TopicFixture(
        name="receipts",
        topic_id=uuid.uuid4().bytes,
        partitions=[PartitionFixture(partition_id=0)],
    )
    log_dir, props = create_kraft_cluster(tmp_path, [t1, t2])
    b_p0 = encode_record_batch([encode_record(b"pay-1")])
    b_p1 = encode_record_batch([encode_record(b"pay-2")])
    b_r0 = encode_record_batch([encode_record(b"rcpt-1")])

    with server(str(props), port=PORT) as prog:
        corr = random.randint(1, 500000)
        with connect(PORT) as sock:
            req = build_produce_request(
                corr,
                [
                    ("payments", [(0, b_p0), (1, b_p1)]),
                    ("receipts", [(0, b_r0)]),
                ],
            )
            frame = send_and_recv(sock, req, logs=prog.logs)
            got_corr, responses = parse_produce_response(frame, logs=prog.logs)
            expect_eq(got_corr, corr, "correlation_id", logs=prog.logs())
            expect_eq([r["name"] for r in responses], ["payments", "receipts"], "topic names", logs=prog.logs())
            expect_eq([p["error_code"] for p in responses[0]["partitions"]], [ERR_NONE, ERR_NONE], "payments error_codes", logs=prog.logs())
            expect_eq([p["error_code"] for p in responses[1]["partitions"]], [ERR_NONE], "receipts error_code", logs=prog.logs())

    expect_eq(decode_record_batches((log_dir / "payments-0" / "00000000000000000000.log").read_bytes()), [[(None, b"pay-1")]])
    expect_eq(decode_record_batches((log_dir / "payments-1" / "00000000000000000000.log").read_bytes()), [[(None, b"pay-2")]])
    expect_eq(decode_record_batches((log_dir / "receipts-0" / "00000000000000000000.log").read_bytes()), [[(None, b"rcpt-1")]])
