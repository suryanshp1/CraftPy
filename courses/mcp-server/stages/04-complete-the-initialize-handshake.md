---
order: 4
id: complete-the-initialize-handshake
title: Complete the initialize handshake
difficulty: medium
extension: base
estimate: 25
concepts:
- lifecycle handshake
- protocol versioning
- capabilities
test: test_04_initialize.py
hints:
- Support the `initialize` request by returning `protocolVersion`, `capabilities`, and `serverInfo` (with
  non-empty `name` and `version`).
- 'Remember what you built in Stage 3: `notifications/initialized` has no `"id"`, so it must receive **no**
  response.'
- 'Track two booleans on your server state: `initialize_called` and `initialized` (set `initialized =
  True` only when `notifications/initialized` arrives after `initialize`). You will enforce them in Stage
  8.'
- "```python\nSUPPORTED_VERSIONS = (\"2025-03-26\", \"2024-11-05\")\nSERVER_INFO = {\"name\": \"byo-mcp-server\"\
  , \"version\": \"0.1.0\"}\n\ndef handle_initialize(self, req_id, params):\n    requested = params.get(\"\
  protocolVersion\") if isinstance(params, dict) else None\n    version = requested if requested in SUPPORTED_VERSIONS\
  \ else SUPPORTED_VERSIONS[0]\n    self.initialize_called = True\n    return jsonrpc_result(req_id, {\n\
  \        \"protocolVersion\": version,\n        \"capabilities\": {\"tools\": {}},\n        \"serverInfo\"\
  : SERVER_INFO,\n    })\n```"
ref_files:
- app/main.py
check:
  question: Why does MCP exchange protocolVersion and capabilities during initialize before any tool calls?
  options:
    - So client and server agree on a compatible wire contract and know which optional features
      (tools, resources, prompts) actually exist
    - To encrypt every stdio line with TLS
    - To bypass JSON parsing on subsequent messages
  answer: 0
  explanation: Capability negotiation prevents clients from issuing unsupported RPCs and lets older
    and newer MCP hosts interoperate cleanly.
---

Before an MCP host calls any tools or reads any files, both sides introduce themselves in a
two-step handshake:

1. Client sends an **`initialize`** request with its protocol version, capabilities, and info.
2. Server responds with its own **`protocolVersion`**, **`capabilities`**, and **`serverInfo`**.
3. Client sends the **`notifications/initialized`** notification (no response expected).

## Your task

1. Handle the `initialize` method and respond with a result object containing:
   - `protocolVersion` — a non-empty string (echo `"2025-03-26"` or `"2024-11-05"` if requested, otherwise default to `"2025-03-26"`).
   - `capabilities` — a JSON object describing what your server supports (e.g. `{"tools": {}}` — you will add `resources` and `prompts` in later stages).
   - `serverInfo` — an object with non-empty string fields `name` and `version`.
2. Handle the `notifications/initialized` notification silently (no output to `stdout`).
3. Record lifecycle state on your server (`self.initialize_called` and `self.initialized`) so you are ready to enforce it in Stage 8.

## What you need to know

Why is the handshake split into a request **and** a follow-up notification? The client uses
the server's `initialize` response to verify compatibility first. Only after it decides it can
speak the negotiated version does it send `notifications/initialized` to signal that normal
traffic may begin.

## Step by step

1. Wrap your state in a small `McpServer` class (holding `initialize_called = False` and `initialized = False`).
2. Add a handler for `method == "initialize"` that validates `params` (if present, it should be a `dict`), negotiates `protocolVersion`, sets `self.initialize_called = True`, and returns `protocolVersion`, `capabilities`, and `serverInfo`.
3. In your notification branch (`"id" not in msg`), if `method == "notifications/initialized"` and `self.initialize_called` is `True`, set `self.initialized = True`.

## Try it yourself

```bash
printf '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"cli","version":"1.0"}}}\n{"jsonrpc":"2.0","method":"notifications/initialized"}\n{"jsonrpc":"2.0","id":2,"method":"ping"}\n' | python -m app.main
```

You should get **two** lines back: the `initialize` result and the `ping` result.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Replying to `notifications/initialized`** — notifications never receive a response.
- **Forgetting `serverInfo.name` or `serverInfo.version`** — clients reject incomplete server metadata.
- **Using a non-object for `capabilities`** — MCP expects a JSON object (e.g. `{"tools": {}}`), not a list.
