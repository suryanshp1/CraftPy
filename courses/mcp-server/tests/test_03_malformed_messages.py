"""Stage 3 — Reject malformed messages: -32700 parse errors, -32600 invalid requests, silent notifications."""
from harness import expect_eq
from mcp_helpers import INVALID_REQUEST, PARSE_ERROR, McpClient, expect_error, expect_result


def test_rejects_invalid_json_and_bad_envelopes_and_ignores_notifications():
    with McpClient() as client:
        # Invalid JSON -> Parse error (-32700) with id null.
        client.send_raw("{not valid json")
        expect_error(client.recv_json(), None, PARSE_ERROR, logs=client.logs)

        # Non-object JSON values -> Invalid Request (-32600).
        for raw in ("[1, 2, 3]", '"hello"', "42", "null"):
            client.send_raw(raw)
            expect_error(client.recv_json(), None, INVALID_REQUEST, logs=client.logs)

        # Wrong jsonrpc version.
        client.send_json({"jsonrpc": "1.0", "id": 5, "method": "ping"})
        expect_error(client.recv_json(), 5, INVALID_REQUEST, logs=client.logs)

        # Missing / non-string method.
        client.send_json({"jsonrpc": "2.0", "id": 6})
        expect_error(client.recv_json(), 6, INVALID_REQUEST, logs=client.logs)
        client.send_json({"jsonrpc": "2.0", "id": 7, "method": 123})
        expect_error(client.recv_json(), 7, INVALID_REQUEST, logs=client.logs)

        # Invalid id types (boolean, list, dict).
        for bad_id in (True, [1], {"a": 1}):
            client.send_json({"jsonrpc": "2.0", "id": bad_id, "method": "ping"})
            expect_error(client.recv_json(), None, INVALID_REQUEST, logs=client.logs)

        # Blank line is ignored, notification gets no response.
        client.send_raw("   ")
        client.notify("notifications/something", {"info": "hi"})
        client.assert_no_response("after-notify")

        # Valid ping still works after all bad inputs.
        resp = client.request(99, "ping")
        expect_eq(expect_result(resp, 99, logs=client.logs), {}, "ping after errors", client.logs())
