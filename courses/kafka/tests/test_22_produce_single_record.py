"""Stage 22 — Produce a single record and persist it to disk."""
import random
import uuid

from harness import server, connect, expect_eq
from kafka_helpers import (
    PORT,
    ERR_NONE,
    PartitionFixture,
    TopicFixture,
    build_fetch_request,
    build_produce_request,
    create_kraft_cluster,
    decode_record_batches,
    encode_record,
    encode_record_batch,
    parse_fetch_response,
    parse_produce_response,
    send_and_recv,
)


def test_produce_single_record_persisted(tmp_path):
    tid = uuid.uuid4().bytes
    topic = TopicFixture(
        name="inbox",
        topic_id=tid,
        partitions=[PartitionFixture(partition_id=0)],
    )
    log_dir, props = create_kraft_cluster(tmp_path, [topic])
    batch = encode_record_batch([encode_record(b"single-message", key=b"k0")], base_offset=0)

    with server(str(props), port=PORT) as prog:
        with connect(PORT) as sock:
            corr = random.randint(1, 500000)
            resp_frame = send_and_recv(sock, build_produce_request(corr, [("inbox", [(0, batch)])]), logs=prog.logs)
            got_corr, responses = parse_produce_response(resp_frame, logs=prog.logs)
            expect_eq(got_corr, corr, "correlation_id", logs=prog.logs())
            expect_eq(responses[0]["partitions"][0]["error_code"], ERR_NONE, "produce error_code", logs=prog.logs())

            log_file = log_dir / "inbox-0" / "00000000000000000000.log"
            on_disk = log_file.read_bytes()
            expect_eq(on_disk, batch, "persisted partition log bytes", logs=prog.logs())

            # Round-trip via Fetch API
            fetch_frame = send_and_recv(sock, build_fetch_request(corr + 1, [(tid, [0])]), logs=prog.logs)
            _fc, _te, _sid, fetch_resps = parse_fetch_response(fetch_frame, logs=prog.logs)
            decoded = decode_record_batches(fetch_resps[0]["partitions"][0]["records"], logs=prog.logs)
            expect_eq(decoded, [[(b"k0", b"single-message")]], "fetched produced record", logs=prog.logs())
