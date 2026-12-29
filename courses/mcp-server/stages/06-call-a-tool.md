---
order: 6
id: call-a-tool
title: Call a tool
difficulty: medium
extension: base
estimate: 25
concepts:
- tools/call
- MCP content blocks
- UTF-8 text
test: test_06_call_tool.py
hints:
- 'Tool invocation uses method `"tools/call"` with `params = {"name": "...", "arguments": {...}}`.'
- 'Return `{"content": [{"type": "text", "text": message}], "isError": False}`.'
- Handle Unicode cleanly — Python's `json.dumps` handles UTF-8 characters safely (default `ensure_ascii=True`
  escapes them into valid JSON that any client decodes identically).
- "```python\nif method == \"tools/call\":\n    name = params.get(\"name\")\n    arguments = params.get(\"\
  arguments\", {})\n    if name == \"echo\":\n        return jsonrpc_result(req_id, {\n            \"\
  content\": [{\"type\": \"text\", \"text\": arguments[\"message\"]}],\n            \"isError\": False,\n\
  \        })\n```"
ref_files:
- app/main.py
check:
  question: 'Why does MCP return tool outputs as typed content blocks (e.g. [{"type": "text", "text":
    ...}]) rather than a raw string?'
  options:
    - A uniform array allows tools to return text, images, or resource references in one extensible
      envelope
    - JSON does not allow top-level string values inside objects
    - Arrays compress stdout automatically
  answer: 0
  explanation: Typed content blocks keep the response schema future-proof across multimodal and
    structured tool outputs.
---

Listing tools tells the model what is available. Now let's execute one. In MCP, tool calls
return an array of structured **content blocks** (text, images, or embedded resources) so
clients can display them or feed them straight back into the model's context.

## Your task

Handle the **`tools/call`** method for the `echo` tool:

- Request:

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/call",
  "params": {
    "name": "echo",
    "arguments": {"message": "hello MCP"}
  }
}
```

- Response:

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "content": [{"type": "text", "text": "hello MCP"}],
    "isError": false
  }
}
```

Make sure arbitrary strings — including Unicode characters and punctuation — round-trip
verbatim.

## What you need to know

Why is `content` a **list** instead of a single string? A real tool might return a summary
paragraph *plus* a generated image or a reference to a file resource. Wrapping every output in
`[{"type": "text", "text": "..."}]` keeps the wire format uniform across all tools.

In Stages 9 and 10 you will harden `tools/call` against malformed calls, unknown tool names,
and invalid argument schemas.

## Step by step

1. Add a `_handle_tools_call(req_id, params)` method to your server class.
2. Read `name = params.get("name")` and `arguments = params.get("arguments", {})`.
3. When `name == "echo"`, return `content` with a single `{"type": "text", "text": arguments["message"]}` block and `"isError": False`.

## Try it yourself

```bash
printf '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"cli","version":"1.0"}}}\n{"jsonrpc":"2.0","method":"notifications/initialized"}\n{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"echo","arguments":{"message":"hello MCP"}}}\n' | python -m app.main
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Returning `{"text": "..."}` directly instead of `{"content": [{"type": "text", "text": "..."}]}`** — MCP clients expect the `content` list.
- **Mangling Unicode** — let `json.dumps()` handle escaping; never strip non-ASCII characters.
- **Hardcoding the echoed message** — always read `arguments["message"]` verbatim.
