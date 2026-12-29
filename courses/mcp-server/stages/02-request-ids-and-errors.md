---
order: 2
id: request-ids-and-errors
title: Request IDs and errors
difficulty: easy
extension: base
estimate: 20
concepts:
- JSON-RPC error objects
- request correlation
- method dispatch
test: test_02_ids_and_errors.py
hints:
- Copy `msg["id"]` verbatim into your response so integers stay integers (`0` stays `0`, not `"0"` or
  `null`) and strings stay strings.
- The JSON-RPC 2.0 code for an unknown method is `-32601` (`Method not found`).
- Write tiny helpers `jsonrpc_result(req_id, result)` and `jsonrpc_error(req_id, code, message)` so every
  response has the exact right shape.
- "```python\nMETHOD_NOT_FOUND = -32601\n\ndef jsonrpc_result(req_id, result):\n    return {\"jsonrpc\"\
  : \"2.0\", \"id\": req_id, \"result\": result}\n\ndef jsonrpc_error(req_id, code, message):\n    return\
  \ {\n        \"jsonrpc\": \"2.0\",\n        \"id\": req_id,\n        \"error\": {\"code\": code, \"\
  message\": message},\n    }\n```"
ref_files:
- app/main.py
check:
  question: "Why must a JSON-RPC server treat id: 0 differently from a missing id (notification)?"
  options:
    - "0 is falsy in Python! Writing `if not req_id:` silently drops a valid request instead of
      replying with `id: 0`"
    - JSON-RPC forbids zero as a request identifier
    - Notifications always carry string IDs
  answer: 0
  explanation: Always check `"id" in msg` rather than truthiness — `0` and `""` are valid JSON-RPC IDs
    that require a response.
---

AI hosts often send several requests over the same pipe and match each reply back to the
request that triggered it using the `"id"` field. They also need a standard way to learn when
they asked for a method your server does not implement.

## Your task

1. Echo the exact request `"id"` (including `0`, positive integers, and strings) back in every response — without changing its type.
2. When a request names a method your server does not recognize, return a JSON-RPC 2.0 error object with code **`-32601`** and a non-empty `"message"`:

```json
{"jsonrpc": "2.0", "id": "bad-1", "error": {"code": -32601, "message": "Method not found: does/not/exist"}}
```

3. Keep reading from `stdin` after returning an error — one bad method name must never crash the server.

## What you need to know

A JSON-RPC 2.0 response carries **either** `"result"` **or** `"error"`, never both:

- Success: `{"jsonrpc": "2.0", "id": <id>, "result": <object>}`
- Failure: `{"jsonrpc": "2.0", "id": <id>, "error": {"code": <int>, "message": <str>}}`

Watch out for `id: 0`! In Python, `0` is falsy, so never write `if msg.get("id"):`. Check key
membership with `"id" in msg` instead.

## Step by step

1. Add `jsonrpc_result()` and `jsonrpc_error()` helper functions.
2. Read `req_id = msg.get("id")` and pass it through untouched for both success and error responses.
3. Add an `else` branch in your dispatcher that returns `-32601` for unknown methods.

## Try it yourself

```bash
printf '{"jsonrpc":"2.0","id":0,"method":"ping"}\n{"jsonrpc":"2.0","id":"abc","method":"nope"}\n' | python -m app.main
```

You should get two lines back: the `ping` result with `"id": 0`, and the `-32601` error with
`"id": "abc"`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using `if req_id:` instead of `if "id" in msg:`** — treats `id: 0` and `id: ""` as missing.
- **Returning both `"result"` and `"error"`** — violates JSON-RPC 2.0.
- **Exiting or raising an exception on an unknown method** — real clients expect the server to stay alive and keep serving later requests.
