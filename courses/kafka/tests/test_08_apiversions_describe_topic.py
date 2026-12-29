"""Stage 8 — Include DescribeTopicPartitions (key 75, v0) in ApiVersions."""
import random

from harness import server, connect, expect_eq, check
from kafka_helpers import (
    PORT,
    API_DESCRIBE_TOPIC_PARTITIONS,
    ERR_NONE,
    build_api_versions_request,
    parse_api_versions_response,
    send_and_recv,
)


def test_api_versions_includes_describe_topic_partitions():
    with server(port=PORT) as prog:
        corr = random.randint(1, 500000)
        with connect(PORT) as sock:
            frame = send_and_recv(sock, build_api_versions_request(corr, api_version=4), logs=prog.logs)
            got_corr, err_code, apis = parse_api_versions_response(frame, logs=prog.logs)
            expect_eq(got_corr, corr, "correlation_id", logs=prog.logs())
            expect_eq(err_code, ERR_NONE, "error_code", logs=prog.logs())
            check(
                API_DESCRIBE_TOPIC_PARTITIONS in apis,
                f"Expected DescribeTopicPartitions (key 75) in ApiVersions response, got {apis}",
                logs=prog.logs(),
            )
            expect_eq(apis[API_DESCRIBE_TOPIC_PARTITIONS], (0, 0), "DescribeTopicPartitions version range", logs=prog.logs())
