"""Stage 4 — Complete the initialize handshake."""
from harness import check, expect_eq
from mcp_helpers import CLIENT_INFO, PROTOCOL_VERSION, McpClient, expect_result


def test_initialize_handshake_and_initialized_notification():
    with McpClient() as client:
        resp = client.request(
            1,
            "initialize",
            {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {},
                "clientInfo": CLIENT_INFO,
            },
        )
        result = expect_result(resp, 1, logs=client.logs)

        version = result.get("protocolVersion")
        check(
            isinstance(version, str) and bool(version.strip()),
            f"initialize result must include a non-empty 'protocolVersion' string, got {result!r}",
            client.logs(),
        )
        check(
            isinstance(result.get("capabilities"), dict),
            f"initialize result must include a 'capabilities' object, got {result!r}",
            client.logs(),
        )
        info = result.get("serverInfo")
        check(
            isinstance(info, dict)
            and isinstance(info.get("name"), str) and bool(info["name"].strip())
            and isinstance(info.get("version"), str) and bool(info["version"].strip()),
            f"initialize result must include serverInfo with non-empty 'name' and 'version', got {info!r}",
            client.logs(),
        )

        # The follow-up notification must produce NO response.
        client.notify("notifications/initialized")
        client.assert_no_response("post-init-ping")

        # A second ping keeps working cleanly.
        r2 = client.request(2, "ping")
        expect_eq(expect_result(r2, 2, logs=client.logs), {}, "ping result", client.logs())
