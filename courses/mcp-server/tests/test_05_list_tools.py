"""Stage 5 — List tools: tools/list advertises valid tool definitions including echo."""
from harness import check
from mcp_helpers import McpClient, expect_result


def test_tools_list_advertises_echo_with_input_schema():
    with McpClient() as client:
        init = client.initialize()
        check(
            isinstance(init.get("capabilities", {}).get("tools"), dict),
            f"initialize capabilities should declare 'tools': {{}}, got {init.get('capabilities')!r}",
            client.logs(),
        )

        resp = client.request(2, "tools/list")
        result = expect_result(resp, 2, logs=client.logs)
        tools = result.get("tools")
        check(isinstance(tools, list) and len(tools) >= 1, f"Expected non-empty 'tools' list, got {result!r}", client.logs())

        by_name = {}
        for tool in tools:
            check(isinstance(tool, dict), f"Each tool must be an object, got {tool!r}", client.logs())
            name = tool.get("name")
            check(isinstance(name, str) and bool(name.strip()), f"Tool missing valid 'name': {tool!r}", client.logs())
            check(isinstance(tool.get("description"), str) and bool(tool["description"].strip()), f"Tool {name!r} missing 'description'", client.logs())
            schema = tool.get("inputSchema")
            check(isinstance(schema, dict) and schema.get("type") == "object", f"Tool {name!r} inputSchema must have type 'object', got {schema!r}", client.logs())
            check(isinstance(schema.get("properties"), dict), f"Tool {name!r} inputSchema must have 'properties' object, got {schema!r}", client.logs())
            by_name[name] = tool

        check("echo" in by_name, f"Expected tool 'echo' in tools/list, found {sorted(by_name)}", client.logs())
        echo_schema = by_name["echo"]["inputSchema"]
        check(
            echo_schema["properties"].get("message", {}).get("type") == "string",
            f"echo.inputSchema.properties.message should have type 'string', got {echo_schema!r}",
            client.logs(),
        )
        check(
            "message" in echo_schema.get("required", []),
            f"echo.inputSchema.required should include 'message', got {echo_schema!r}",
            client.logs(),
        )
