---
order: 8
id: reject-requests-before-initialization
title: Reject requests before initialization
difficulty: easy
extension: base
estimate: 15
concepts:
- state machines
- MCP lifecycle
- error code -32002
test: test_08_require_init.py
hints:
- Allow `ping` and `initialize` before initialization completes — everything else in your MCP capabilities
  (`tools/*`, `resources/*`, `prompts/*`) requires `self.initialized == True`.
- Return error code `-32002` with a clear message like `"Server not initialized"`.
- Keep the unknown-method check (`-32601`) **before** the initialization gate so Stage 2's test for an
  unknown method before `initialize` still returns `-32601`.
- "```python\nSERVER_NOT_INITIALIZED = -32002\nINITIALIZED_ONLY_METHODS = frozenset({\n    \"tools/list\"\
  , \"tools/call\",\n    \"resources/list\", \"resources/read\",\n    \"prompts/list\", \"prompts/get\"\
  ,\n})\n\nif method == \"ping\":\n    return jsonrpc_result(req_id, {})\nif method == \"initialize\"\
  :\n    return self._handle_initialize(req_id, params)\nif method not in INITIALIZED_ONLY_METHODS:\n\
  \    return jsonrpc_error(req_id, METHOD_NOT_FOUND, f\"Method not found: {method}\")\nif not self.initialized:\n\
  \    return jsonrpc_error(req_id, SERVER_NOT_INITIALIZED, \"Server not initialized\")\n```"
ref_files:
- app/main.py
check:
  question: Why should a stdio MCP server enforce a lifecycle state machine rejecting tools/list
    before initialize?
  options:
    - It prevents clients from bypassing version/capability negotiation and hitting half-initialized
      server state
    - Stdio pipes cannot carry more than two messages
    - JSON-RPC forbids methods with slashes before initialize
  answer: 0
  explanation: Explicit lifecycle states (uninitialized -> initialized) catch misbehaving clients
    deterministically with standard error code -32002.
---

Remember those two booleans you saved back in Stage 4 — `initialize_called` and
`initialized`? Now it's time to enforce them. A client that skips the handshake and jumps
straight to calling tools shouldn't be allowed through.

## Your task

Enforce the MCP initialization state machine:

1. **`ping`** — always allowed, before or after initialization.
2. **`initialize`** — allowed before initialization (optionally reject a second `initialize` call with `-32600`).
3. **Unknown methods** — continue returning **`-32601`** (`Method not found`).
4. **MCP capability methods** (`tools/list`, `tools/call`, and later `resources/*` and `prompts/*`) — if `self.initialized` is `False`, reject with error code **`-32002`** (`Server not initialized`) and preserve the request `"id"`.
5. **Crucial edge case:** after the server responds to `initialize`, `self.initialized` is still `False` until the client sends `notifications/initialized`. Calls in between those two steps must also receive **`-32002`**.

## What you need to know

Protocol servers are **state machines**. Enforcing transition order prevents subtle bugs
where a tool runs before version negotiation has finished or before the client confirmed it
is ready.

```
[Started] --(initialize)--> [Awaiting initialized] --(notifications/initialized)--> [Ready]
```

## Step by step

1. Define `SERVER_NOT_INITIALIZED = -32002` and `INITIALIZED_ONLY_METHODS`.
2. In `_dispatch()`, handle `ping` and `initialize` first.
3. Return `-32601` for methods not in `INITIALIZED_ONLY_METHODS`.
4. Check `if not self.initialized:` and return `-32002`.
5. Make sure `notifications/initialized` only flips `self.initialized = True` if `self.initialize_called` is already `True`.

## Try it yourself

```bash
printf '{"jsonrpc":"2.0","id":1,"method":"ping"}\n{"jsonrpc":"2.0","id":2,"method":"tools/list"}\n' | python -m app.main
```

Line 1 returns `{"result": {}}`; line 2 returns error `-32002`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Setting `self.initialized = True` inside `_handle_initialize()`** — that lets clients skip `notifications/initialized`.
- **Blocking `ping` before initialization** — health checks must work at any point in the server's lifetime.
- **Returning `-32002` for unknown methods** — breaks clients checking for `-32601` (`Method not found`).
