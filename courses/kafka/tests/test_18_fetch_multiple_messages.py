"""Stage 18 — Fetch multiple messages (multiple batches) from disk."""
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


def test_fetch_multiple_messages_from_disk(tmp_path):
    tid = uuid.uuid4().bytes
    batch1 = encode_record_batch(
        [
            encode_record(b"msg-1", key=b"a", offset_delta=0),
            encode_record(b"msg-2", key=b"b", offset_delta=1),
        ],
        base_offset=0,
    )
    batch2 = encode_record_batch(
        [encode_record(b"msg-3", key=None, offset_delta=0)],
        base_offset=2,
    )
    topic = TopicFixture(
        name="stream",
        topic_id=tid,
        partitions=[PartitionFixture(partition_id=0, batches=[batch1, batch2])],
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
            expect_eq(p["records"], batch1 + batch2, "concatenated RecordBatch bytes", logs=prog.logs())
            decoded = decode_record_batches(p["records"], logs=prog.logs)
            expect_eq(
                decoded,
                [[(b"a", b"msg-1"), (b"b", b"msg-2")], [(None, b"msg-3")]],
                "decoded batches",
                logs=prog.logs(),
            )
