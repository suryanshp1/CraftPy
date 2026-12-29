---
order: 9
id: reject-broken-tool-calls
title: Reject broken tool calls
difficulty: easy
extension: base
estimate: 20
concepts:
- protocol errors vs tool errors
- -32602
- isError
test: test_09_broken_tool_calls.py
hints:
- Check `isinstance(params, dict)` first, then check `name` is a non-empty `str`, then look `name` up
  in `TOOLS_BY_NAME` — return `-32602` for any failure.
- 'Keep `isError: True` strictly for **runtime failures inside a valid tool** (such as searching a subdirectory
  that doesn''t exist or trying to escape `--root`).'
- "```python\nINVALID_PARAMS = -32602\nTOOLS_BY_NAME = {t[\"name\"]: t for t in TOOLS}\n\nif not isinstance(params,\
  \ dict):\n    return jsonrpc_error(req_id, INVALID_PARAMS, \"'params' must be an object\")\nname = params.get(\"\
  name\")\nif not isinstance(name, str) or not name:\n    return jsonrpc_error(req_id, INVALID_PARAMS,\
  \ \"Missing or invalid tool 'name'\")\ntool = TOOLS_BY_NAME.get(name)\nif tool is None:\n    return\
  \ jsonrpc_error(req_id, INVALID_PARAMS, f\"Unknown tool: {name}\")\n```"
ref_files:
- app/main.py
check:
  question: When a tool itself fails at runtime (vs. an unknown tool name), how do MCP servers
    typically distinguish protocol errors from tool execution errors?
  options:
    - "Unknown methods/tools return JSON-RPC errors, while recoverable tool execution failures
      return a result with `isError: true` so the LLM can read and recover"
    - Crash the Python process with sys.exit(1)
    - Silently return an empty string with no error flag
  answer: 0
  explanation: Distinguishing protocol violations from tool errors lets the agent inspect the failure
    message and retry with corrected inputs.
---

MCP draws an important line between two completely different kinds of failure when invoking a
tool:

- **Protocol error** (`"error"` with code **`-32602`**): the client sent a broken `tools/call` request — missing `params`, non-string `name`, or an unknown tool name. The host itself made a mistake.
- **Tool execution error** (`"result"` with `"isError": true`): the request was valid and the tool ran, but the tool's work failed (for example, `search_files` was given a subdirectory that doesn't exist). The LLM reads the error text and can retry with better inputs!

## Your task

In `_handle_tools_call()`:

1. Return JSON-RPC error **`-32602`** (`Invalid params`) when:
   - `params` is missing or not a JSON object (`dict`).
   - `params["name"]` is missing, empty, or not a string.
   - `params["name"]` does not match any registered tool.
2. Return a JSON-RPC **result** with `"isError": True` and a descriptive text content item when a valid tool fails at runtime (e.g. `search_files` called with a nonexistent `subdir` or traversal `subdir`).
3. Keep the server healthy so subsequent valid calls continue working.

## What you need to know

Why does this distinction matter so much for AI agents? Protocol errors usually abort or
surface as bugs in the host integration, whereas `isError: true` results are fed straight back
to the model so it can self-correct on its next turn.

## Step by step

1. Define `INVALID_PARAMS = -32602` and `TOOLS_BY_NAME = {t["name"]: t for t in TOOLS}`.
2. Guard `params`, `name`, and `tool` lookup at the top of `_handle_tools_call()`.
3. Verify `_tool_search_files()` returns `isError: True` with a text content item for missing/escaping subdirectories.

## Try it yourself

```bash
printf '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"cli","version":"1.0"}}}\n{"jsonrpc":"2.0","method":"notifications/initialized"}\n{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"nope","arguments":{}}}\n{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"search_files","arguments":{"query":"x","subdir":"missing"}}}\n' | python -m app.main --root .
```

Line 3 returns an `"error"` object (`-32602`); line 4 returns a `"result"` object with
`"isError": true`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using `KeyError` or `AttributeError`** when `params` is a list or missing `"name"` — always validate types before indexing.
- **Returning `-32601` for an unknown tool** — in MCP, the method `tools/call` *does* exist; the tool name parameter is invalid, so the code is `-32602`.
- **Returning `-32602` for a missing `subdir`** — that's a tool execution failure (`isError: true`).
