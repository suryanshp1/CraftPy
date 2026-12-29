"""Stage 8 — Reject requests before initialization with -32002."""
from harness import expect_eq
from mcp_helpers import CLIENT_INFO, PROTOCOL_VERSION, SERVER_NOT_INITIALIZED, McpClient, expect_error, expect_result


def test_blocks_capability_requests_until_handshake_completes():
    with McpClient() as client:
        # ping is always allowed before initialization.
        p = client.request(1, "ping")
        expect_eq(expect_result(p, 1, logs=client.logs), {}, "pre-init ping", client.logs())

        # tools/list and tools/call must fail before initialize.
        r_list = client.request(2, "tools/list")
        expect_error(r_list, 2, SERVER_NOT_INITIALIZED, logs=client.logs)

        r_call = client.request(3, "tools/call", {"name": "echo", "arguments": {"message": "nope"}})
        expect_error(r_call, 3, SERVER_NOT_INITIALIZED, logs=client.logs)

        # Even after initialize response, notifications/initialized has not arrived yet.
        r_init = client.request(
            4,
            "initialize",
            {"protocolVersion": PROTOCOL_VERSION, "capabilities": {}, "clientInfo": CLIENT_INFO},
        )
        expect_result(r_init, 4, logs=client.logs)
        r_too_early = client.request(5, "tools/list")
        expect_error(r_too_early, 5, SERVER_NOT_INITIALIZED, logs=client.logs)

        # Once notifications/initialized is sent, capability methods succeed.
        client.notify("notifications/initialized")
        r_ok = client.request(6, "tools/list")
        expect_result(r_ok, 6, logs=client.logs)
