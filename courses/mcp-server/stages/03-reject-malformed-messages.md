---
order: 3
id: reject-malformed-messages
title: Reject malformed messages
difficulty: medium
extension: base
estimate: 30
concepts:
- input validation
- JSON-RPC 2.0 envelopes
- notifications
test: test_03_malformed_messages.py
hints:
- 'Wrap `json.loads(line)` in `try ... except json.JSONDecodeError:` and return error code `-32700` with
  `id: null`.'
- In Python, `isinstance(True, int)` is `True`! Check `not isinstance(value, bool)` when validating numeric
  IDs.
- 'A valid JSON-RPC request or notification is a JSON object (`dict`) with `"jsonrpc": "2.0"` and a non-empty
  string `"method"`. If `"params"` is present, it must be a `dict` or `list`.'
- Notifications are valid JSON-RPC messages with **no `"id"` key**. They must receive **no response at
  all**.
- "```python\nPARSE_ERROR = -32700\nINVALID_REQUEST = -32600\n\ndef is_valid_id(value):\n    if value\
  \ is None or isinstance(value, str):\n        return True\n    if isinstance(value, bool):\n       \
  \ return False\n    return isinstance(value, (int, float))\n```"
ref_files:
- app/main.py
check:
  question: "Why does JSON-RPC return Parse error (-32700) with id: null for malformed JSON?"
  options:
    - Because the server could not decode the envelope to extract a valid request ID, yet must still
      respond with a valid JSON-RPC error object
    - Null tells the client to close stdin immediately
    - Error -32700 is only used when a tool times out
  answer: 0
  explanation: Checking parse errors, non-objects, and envelope fields in strict order ensures clients
    receive machine-readable diagnostics instead of crashing.
---

Real clients, proxies, and buggy scripts will eventually send broken JSON, missing fields, or
one-way notifications over your pipe. A reliable server validates every message envelope
before dispatching it.

## Your task

Validate every incoming line in order:

1. **Invalid JSON** (cannot be parsed with `json.loads`) → return **`-32700`** (`Parse error`) with `"id": null`.
2. **Non-object JSON** (arrays like `[1, 2, 3]`, strings, numbers, `null`, booleans) → return **`-32600`** (`Invalid Request`) with `"id": null`.
3. **Invalid `"id"`** (if `"id"` is present and is a boolean, list, or dict) → return **`-32600`** with `"id": null`.
4. **Wrong `"jsonrpc"`** (missing or not strictly `"2.0"`) → return **`-32600`**. Echo `"id"` if present and valid, otherwise `null`.
5. **Missing or invalid `"method"`** (not a non-empty string) → return **`-32600`**. Echo `"id"` if present and valid, otherwise `null`.
6. **Invalid `"params"`** (present, but neither a `dict` nor a `list`) → return **`-32600`**.
7. **Notifications** (valid envelope, **no `"id"` key**) → process silently and write **nothing** to `stdout`.
8. Keep the server running so valid requests after malformed inputs still succeed.

## What you need to know

Why does JSON-RPC distinguish **parse errors** (`-32700`) from **invalid requests** (`-32600`)?

- `-32700` means the bytes on the wire were not even valid JSON.
- `-32600` means the JSON parsed fine, but the object does not obey the JSON-RPC 2.0 envelope rules.

Notifications are how MCP sends one-way events such as `notifications/initialized` or
`notifications/cancelled`. Replying to a notification breaks clients because there is no
pending request ID waiting for a response.

## Step by step

1. Catch `json.JSONDecodeError` around `json.loads(line)` and emit `-32700` with `id: None`.
2. Check `isinstance(msg, dict)`.
3. Validate `"id"` (only if `"id" in msg`), guarding explicitly against `bool`.
4. Validate `msg.get("jsonrpc") == "2.0"`, `method` is a non-empty `str`, and optional `params` is a `dict` or `list`.
5. If `"id" not in msg`, return `None` so nothing is written to `stdout`.

## Try it yourself

```bash
printf '{oops\n[1,2]\n{"jsonrpc":"1.0","id":1,"method":"ping"}\n{"jsonrpc":"2.0","method":"notifications/note"}\n{"jsonrpc":"2.0","id":2,"method":"ping"}\n' | python -m app.main
```

You should see exactly **4** response lines (for `{oops`, `[1,2]`, `jsonrpc: "1.0"`, and `ping` id `2`) — nothing for the notification.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Forgetting Python's `bool` subclass quirk** — `isinstance(True, int)` is `True`! Always check `not isinstance(val, bool)`.
- **Checking `msg.get("id") is None` to detect notifications** — an explicit `{"id": null}` is a request, not a notification. Always check `"id" not in msg`.
- **Returning `-32600` with an invalid `id` like `[1]`** — when the incoming `id` itself is invalid, the response `id` must be `null`.
