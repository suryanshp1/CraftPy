"""Stage 10 — Validate tool arguments against inputSchema."""
import tempfile

from harness import expect_eq
from mcp_helpers import INVALID_PARAMS, McpClient, expect_error, expect_result


def test_validates_required_types_min_length_and_extra_keys():
    with tempfile.TemporaryDirectory() as root:
        with McpClient("--root", root) as client:
            client.initialize()

            bad_calls = [
                # Missing required argument / omitted arguments object.
                ("echo", {}),
                ("search_files", {}),
                # Wrong type for arguments container.
                ("echo", "not-an-object"),
                ("echo", ["hi"]),
                # Wrong type for fields (including bool vs str/int traps).
                ("echo", {"message": 123}),
                ("echo", {"message": True}),
                ("search_files", {"query": 99}),
                ("search_files", {"query": "ok", "subdir": 7}),
                # minLength violation.
                ("search_files", {"query": ""}),
                # Unexpected extra property (additionalProperties: false).
                ("echo", {"message": "hi", "extra": "nope"}),
                ("search_files", {"query": "hi", "limit": 5}),
            ]

            for idx, (name, arguments) in enumerate(bad_calls, start=10):
                resp = client.request(idx, "tools/call", {"name": name, "arguments": arguments})
                expect_error(resp, idx, INVALID_PARAMS, logs=client.logs)

            # Omitting 'arguments' completely when tool has required fields -> -32602.
            expect_error(client.request(50, "tools/call", {"name": "echo"}), 50, INVALID_PARAMS, logs=client.logs)

            # Valid call still passes.
            ok = client.request(51, "tools/call", {"name": "echo", "arguments": {"message": "validated"}})
            expect_eq(expect_result(ok, 51, logs=client.logs)["content"][0]["text"], "validated", "valid echo", client.logs())
