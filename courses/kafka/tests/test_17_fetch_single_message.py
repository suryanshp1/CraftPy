"""Stage 17 — Fetch single message from disk."""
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
    decode_record_batches,
    encode_record,
    encode_record_batch,
    parse_fetch_response,
    send_and_recv,
)


def test_fetch_single_message_from_disk(tmp_path):
    tid = uuid.uuid4().bytes
    batch = encode_record_batch([encode_record(b"hello kafka!", key=b"k1", offset_delta=0)], base_offset=0)
    topic = TopicFixture(
        name="greetings",
        topic_id=tid,
        partitions=[PartitionFixture(partition_id=0, batches=[batch])],
    )
    _log_dir, props = create_kraft_cluster(tmp_path, [topic])
    with server(str(props), port=PORT) as prog:
        corr = random.randint(1, 500000)
        with connect(PORT) as sock:
            frame = send_and_recv(sock, build_fetch_request(corr, [(tid, [0])]), logs=prog.logs)
            got_corr, top_err, _sid, responses = parse_fetch_response(frame, logs=prog.logs)
            expect_eq(got_corr, corr, "correlation_id", logs=prog.logs())
            expect_eq(top_err, ERR_NONE, "top-level error_code", logs=prog.logs())
            p = responses[0]["partitions"][0]
            expect_eq(p["error_code"], ERR_NONE, "partition error_code", logs=prog.logs())
            expect_eq(p["records"], batch, "raw RecordBatch bytes", logs=prog.logs())
            decoded = decode_record_batches(p["records"], logs=prog.logs)
            expect_eq(decoded, [[(b"k1", b"hello kafka!")]], "decoded records", logs=prog.logs())
