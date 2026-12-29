"""Stage 9 — Reject broken tool calls: protocol errors (-32602) vs tool execution errors (isError: true)."""
import tempfile

from harness import check, expect_eq
from mcp_helpers import INVALID_PARAMS, McpClient, expect_error, expect_result


def test_distinguishes_protocol_errors_from_tool_errors():
    with tempfile.TemporaryDirectory() as root:
        with McpClient("--root", root) as client:
            client.initialize()

            # Missing or non-object params -> -32602.
            expect_error(client.request(2, "tools/call"), 2, INVALID_PARAMS, logs=client.logs)
            expect_error(client.request(3, "tools/call", ["bad"]), 3, INVALID_PARAMS, logs=client.logs)

            # Missing or non-string tool name -> -32602.
            expect_error(client.request(4, "tools/call", {"arguments": {}}), 4, INVALID_PARAMS, logs=client.logs)
            expect_error(client.request(5, "tools/call", {"name": 42, "arguments": {}}), 5, INVALID_PARAMS, logs=client.logs)

            # Unknown tool name -> -32602.
            expect_error(
                client.request(6, "tools/call", {"name": "no_such_tool", "arguments": {}}),
                6,
                INVALID_PARAMS,
                logs=client.logs,
            )

            # Tool execution failure (missing subdir inside valid tool call) -> result with isError=True.
            r_missing_dir = client.request(
                7,
                "tools/call",
                {"name": "search_files", "arguments": {"query": "abc", "subdir": "does_not_exist"}},
            )
            res = expect_result(r_missing_dir, 7, logs=client.logs)
            check(res.get("isError") is True, f"Expected isError=True for missing subdir, got {res!r}", client.logs())
            check(
                isinstance(res.get("content"), list) and len(res["content"]) >= 1 and res["content"][0].get("type") == "text",
                f"Tool error result must include text content explaining the failure, got {res!r}",
                client.logs(),
            )

            # Server remains healthy.
            r_ok = client.request(8, "tools/call", {"name": "echo", "arguments": {"message": "still alive"}})
            expect_eq(expect_result(r_ok, 8, logs=client.logs)["content"][0]["text"], "still alive", "echo after errors", client.logs())
