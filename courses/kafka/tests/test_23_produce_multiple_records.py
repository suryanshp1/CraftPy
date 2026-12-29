"""Stage 23 — Produce multiple records to a partition."""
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


def test_produce_multiple_records(tmp_path):
    topic = TopicFixture(
        name="audit",
        topic_id=uuid.uuid4().bytes,
        partitions=[PartitionFixture(partition_id=0)],
    )
    log_dir, props = create_kraft_cluster(tmp_path, [topic])
    batch = encode_record_batch(
        [
            encode_record(b"event-1", key=b"1", offset_delta=0),
            encode_record(b"event-2", key=b"2", offset_delta=1),
            encode_record(b"event-3", key=b"3", offset_delta=2),
        ],
        base_offset=0,
    )

    with server(str(props), port=PORT) as prog:
        corr = random.randint(1, 500000)
        with connect(PORT) as sock:
            frame = send_and_recv(sock, build_produce_request(corr, [("audit", [(0, batch)])]), logs=prog.logs)
            got_corr, responses = parse_produce_response(frame, logs=prog.logs)
            expect_eq(got_corr, corr, "correlation_id", logs=prog.logs())
            expect_eq(responses[0]["partitions"][0]["error_code"], ERR_NONE, "error_code", logs=prog.logs())

    log_file = log_dir / "audit-0" / "00000000000000000000.log"
    decoded = decode_record_batches(log_file.read_bytes())
    expect_eq(decoded, [[(b"1", b"event-1"), (b"2", b"event-2"), (b"3", b"event-3")]], "decoded records on disk")
