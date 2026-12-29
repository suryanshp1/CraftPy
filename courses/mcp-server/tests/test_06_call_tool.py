"""Stage 6 — Call a tool: tools/call executes echo and returns MCP text content."""
import random

from harness import check, expect_eq
from mcp_helpers import McpClient, expect_result


def test_call_echo_tool_returns_text_content():
    msg_a = f"hello-mcp-{random.randint(1000, 9999)}"
    msg_b = "unicode check: cafe — ok!"
    with McpClient() as client:
        client.initialize()

        for req_id, message in ((2, msg_a), (3, msg_b)):
            resp = client.request(req_id, "tools/call", {"name": "echo", "arguments": {"message": message}})
            result = expect_result(resp, req_id, logs=client.logs)
            check(not result.get("isError", False), f"echo returned isError=True: {result!r}", client.logs())
            content = result.get("content")
            check(
                isinstance(content, list) and len(content) == 1 and content[0].get("type") == "text",
                f"Expected single text content item, got {result!r}",
                client.logs(),
            )
            expect_eq(content[0].get("text"), message, "echoed text", client.logs())
