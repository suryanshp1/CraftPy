---
order: 5
id: list-tools
title: List tools
difficulty: easy
extension: base
estimate: 20
concepts:
- tool discovery
- JSON Schema
- MCP capabilities
test: test_05_list_tools.py
hints:
- 'Advertise `"tools": {}` inside `capabilities` in your `initialize` response.'
- Define a module-level `TOOLS` list where every entry has `name`, `description`, and `inputSchema`.
- 'For `echo`, declare `"type": "object"`, `"properties": {"message": {"type": "string", ...}}`, and `"required":
  ["message"]`.'
- "```python\nTOOLS = [\n    {\n        \"name\": \"echo\",\n        \"description\": \"Echo a message\
  \ back verbatim.\",\n        \"inputSchema\": {\n            \"type\": \"object\",\n            \"properties\"\
  : {\n                \"message\": {\"type\": \"string\", \"description\": \"Text to echo back.\"}\n\
  \            },\n            \"required\": [\"message\"],\n            \"additionalProperties\": False,\n\
  \        },\n    },\n]\n```"
ref_files:
- app/main.py
check:
  question: 'If tools/list returns a tool schema but initialize omitted "tools": {} in capabilities,
    what goes wrong?'
  options:
    - Spec-compliant MCP clients assume the server has no tool support and may never call tools/list
      at all
    - Python refuses to serialize the tools list to JSON
    - Every tool automatically runs with empty arguments
  answer: 0
  explanation: Capability flags are the source of truth during host discovery — advertising tools
    without declaring the capability breaks strict clients.
---

An AI model cannot call a tool it does not know exists. After the handshake completes, hosts
call **`tools/list`** to discover each tool's name, purpose, and parameter schema.

## Your task

1. Ensure your `initialize` response declares `"tools": {}` inside `capabilities`.
2. Handle the **`tools/list`** method and return:

```json
{
  "tools": [
    {
      "name": "echo",
      "description": "Echo a message back verbatim.",
      "inputSchema": {
        "type": "object",
        "properties": {
          "message": {"type": "string", "description": "Text to echo back."}
        },
        "required": ["message"],
        "additionalProperties": false
      }
    }
  ]
}
```

You will add `search_files` to this list in Stage 7.

## What you need to know

`inputSchema` is standard **JSON Schema**. AI hosts feed this exact schema directly into the
LLM's function-calling definition so the model knows what arguments to supply and which ones
are required.

Each tool entry needs:

- `name` — short unique identifier (e.g. `"echo"`).
- `description` — plain-English summary of what the tool does.
- `inputSchema` — JSON Schema object with `"type": "object"` and `"properties": {...}`.

## Step by step

1. Add `"tools": {}` to `capabilities` in `_handle_initialize()`.
2. Create a `TOOLS` list with the `echo` definition.
3. Add a branch in your dispatcher for `method == "tools/list"` returning `jsonrpc_result(req_id, {"tools": TOOLS})`.

## Try it yourself

Send `initialize`, `notifications/initialized`, and `tools/list` in sequence:

```bash
printf '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"cli","version":"1.0"}}}\n{"jsonrpc":"2.0","method":"notifications/initialized"}\n{"jsonrpc":"2.0","id":2,"method":"tools/list"}\n' | python -m app.main
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Forgetting `"tools": {}` in `capabilities`** — MCP hosts check capabilities before issuing `tools/list`.
- **Naming the schema field `parameters` or `schema`** — MCP requires the exact camelCase key **`inputSchema`**.
- **Returning a bare list instead of `{"tools": [...]}`** — JSON-RPC `result` is always an object in MCP.
