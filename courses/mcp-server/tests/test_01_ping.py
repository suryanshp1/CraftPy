"""Stage 1 — Respond to a ping."""
from harness import expect_eq
from mcp_helpers import McpClient, expect_result


def test_ping_returns_empty_result_and_exits_cleanly():
    with McpClient() as client:
        resp = client.request(1, "ping")
        result = expect_result(resp, 1, logs=client.logs)
        expect_eq(result, {}, "ping result", client.logs())
        client.close_stdin()
        code = client.wait(timeout=3)
        expect_eq(code, 0, "exit code after stdin closes", client.logs())
