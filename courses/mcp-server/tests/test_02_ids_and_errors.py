"""Stage 2 — Request IDs and errors: echo exact IDs and return -32601 for unknown methods."""
import random

from harness import expect_eq
from mcp_helpers import METHOD_NOT_FOUND, McpClient, expect_error, expect_result


def test_echoes_integer_and_string_ids_and_unknown_methods():
    int_id = random.randint(10, 999)
    str_id = f"req-{random.randint(1000, 9999)}"
    with McpClient() as client:
        r1 = client.request(int_id, "ping")
        expect_eq(expect_result(r1, int_id, logs=client.logs), {}, "ping result", client.logs())

        r2 = client.request(str_id, "ping")
        expect_eq(expect_result(r2, str_id, logs=client.logs), {}, "ping result", client.logs())

        r3 = client.request(0, "ping")
        expect_eq(expect_result(r3, 0, logs=client.logs), {}, "ping result for id=0", client.logs())

        unknown = client.request("bad-1", "does/not/exist")
        expect_error(unknown, "bad-1", METHOD_NOT_FOUND, logs=client.logs)

        # Server must stay alive after returning an error.
        r4 = client.request(42, "ping")
        expect_eq(expect_result(r4, 42, logs=client.logs), {}, "follow-up ping result", client.logs())
