---
order: 10
id: validate-tool-arguments
title: Validate tool arguments
difficulty: medium
extension: base
estimate: 30
concepts:
- JSON Schema validation
- defensive parsing
- bool vs int
test: test_10_validate_args.py
hints:
- Write a reusable `validate_against_schema(arguments, schema)` function that returns an error message
  string if invalid, or `None` if valid.
- 'Check: (1) `arguments` is a `dict`, (2) every key in `schema[''required'']` is present, (3) if `additionalProperties`
  is `False`, reject keys not in `properties`, (4) each field''s Python type matches its JSON Schema type
  (remember `isinstance(True, int)` is `True`!).'
- 'Enforce `minLength` for strings so `search_files` rejects `{"query": ""}` with `-32602`.'
- If the caller omits `"arguments"` completely, treat it as `{}` so tools with required arguments properly
  fail with `-32602`.
- "```python\ndef validate_against_schema(arguments, schema):\n    if not isinstance(arguments, dict):\n\
  \        return \"'arguments' must be a JSON object\"\n    props = schema.get(\"properties\", {})\n\
  \    for key in schema.get(\"required\", []):\n        if key not in arguments:\n            return\
  \ f\"Missing required argument: '{key}'\"\n    if schema.get(\"additionalProperties\", True) is False:\n\
  \        for key in arguments:\n            if key not in props:\n                return f\"Unexpected\
  \ argument: '{key}'\"\n    for key, value in arguments.items():\n        spec = props.get(key)\n   \
  \     if not spec:\n            continue\n        if spec.get(\"type\") == \"string\":\n           \
  \ if not isinstance(value, str):\n                return f\"Argument '{key}' must be a string\"\n  \
  \          if \"minLength\" in spec and len(value) < spec[\"minLength\"]:\n                return f\"\
  Argument '{key}' must have length >= {spec['minLength']}\"\n    return None\n```"
ref_files:
- app/main.py
check:
  question: Why is `isinstance(x, int)` a subtle bug in Python when validating JSON Schema integer arguments?
  options:
    - Because `bool` is a subclass of `int` in Python (`isinstance(True, int)` is True!), so
      booleans sneak through unless excluded
    - JSON numbers are always decoded as strings
    - Python ints cannot be negative
  answer: 0
  explanation: Strict JSON Schema validation in Python must explicitly reject `isinstance(x, bool)`
    when checking `int` or `float`.
---

Advertising an `inputSchema` in `tools/list` is only half the contract. Models and buggy
clients still send missing fields, wrong types, empty strings, or hallucinated extra
parameters. You need to validate `arguments` against `tool["inputSchema"]` before running any
tool handler.

## Your task

Validate `params.get("arguments", {})` against `tool["inputSchema"]` in `_handle_tools_call()`
and return JSON-RPC error **`-32602`** (`Invalid params`) whenever validation fails:

1. `arguments` is not a JSON object (`dict`).
2. A key listed in `required` is missing (including when `arguments` is omitted completely).
3. `additionalProperties` is `false` and an unexpected key is present.
4. A property value does not match its declared JSON Schema `type` (`string`, `integer`, `number`, `boolean`, `array`, `object`).
5. A string violates `minLength` (e.g. `search_files` with `{"query": ""}`).

Make sure `echo` and `search_files` both declare `"additionalProperties": False` in their
schemas, and `search_files.query` declares `"minLength": 1`.

## What you need to know

**JSON Schema without external libraries.** Production SDKs often use `jsonschema` or
Pydantic, which pull in heavy dependencies. For a compact tool server, a 35-line validator
handles every rule cleanly and teaches you exactly what schema validation enforces at runtime.

Watch Python's classic gotcha: `isinstance(True, int)` is **`True`**. Always guard `integer`
and `number` checks with `and not isinstance(value, bool)`.

## Step by step

1. Implement `validate_against_schema(arguments, schema)`.
2. In `_handle_tools_call()`, default missing `arguments` to `{}` and call `validate_against_schema(arguments, tool["inputSchema"])`.
3. If an error string is returned, respond with `jsonrpc_error(req_id, INVALID_PARAMS, err)`.
4. Verify your valid `echo` and `search_files` calls still succeed.

## Try it yourself

```bash
printf '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"cli","version":"1.0"}}}\n{"jsonrpc":"2.0","method":"notifications/initialized"}\n{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"echo","arguments":{"message":123}}}\n{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"echo","arguments":{"message":"ok","extra":true}}}\n' | python -m app.main --root .
```

Both tool calls should return error code `-32602`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Skipping validation when `"arguments"` is omitted** — `tools/call` with `{"name": "echo"}` must fail with `-32602`, not raise `KeyError`.
- **Using `if not value:` for `minLength`** — be explicit with `len(value) < min_len`.
- **Checking `isinstance(value, int)` without excluding `bool`** — lets booleans sneak past integer/number checks.
