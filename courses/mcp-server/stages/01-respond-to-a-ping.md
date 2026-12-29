---
order: 1
id: respond-to-a-ping
title: Respond to a ping
difficulty: very_easy
extension: base
estimate: 15
concepts:
  - stdio
  - JSON-RPC 2.0
  - flushing stdout
test: test_01_ping.py
hints:
  - Iterate line by line with `for line in sys.stdin:` — when stdin closes, the loop finishes and
    your program exits with code 0.
  - Send debug logs to `sys.stderr`, never `sys.stdout`. A single stray `print(...)` corrupts the
    JSON-RPC stream.
  - Always terminate each response with `\n` and flush stdout (`print(json.dumps(resp), flush=True)`
    or `sys.stdout.flush()`).
  - |-
    ```python
    import json
    import sys

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        msg = json.loads(line)
        if msg.get("method") == "ping":
            resp = {"jsonrpc": "2.0", "id": msg.get("id"), "result": {}}
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
    ```
ref_files:
  - app/main.py
check:
  question: Over stdio transport, where MUST debug logs be written in an MCP server?
  options:
    - "`stdout` alongside JSON-RPC messages"
    - "`stderr` — `stdout` must carry strictly framed JSON-RPC messages only"
    - A socket on port 8080
  answer: 1
  explanation: Any stray `print()` on stdout corrupts the JSON-RPC stream and immediately breaks MCP clients.
---

Every MCP server over **stdio** is just a regular command-line program that reads one JSON
message per line from `stdin` and writes one JSON response per line to `stdout`. Before adding
tools, resources, or prompts, you need that message loop working cleanly.

## Your task

Make `python -m app.main` read newline-delimited JSON-RPC 2.0 messages from `stdin`.

- When you receive a `ping` request:

```json
{"jsonrpc": "2.0", "id": 1, "method": "ping"}
```

- Write back a JSON-RPC result with an empty object on a single line and flush immediately:

```json
{"jsonrpc": "2.0", "id": 1, "result": {}}
```

- Ignore blank lines.
- When `stdin` closes (EOF), exit cleanly with status code `0`.

## What you need to know

**stdin/stdout vs stderr.** In MCP stdio transport, `stdout` is strictly a binary-clean wire
protocol channel — only valid JSON-RPC messages belong there. Any human-readable logs belong
on `stderr`:

```python
print("MCP server starting", file=sys.stderr, flush=True)
```

**Why flushing matters.** Python buffers `stdout` when it is connected to a pipe (not a
terminal). Without `flush=True`, your response sits in memory and the client waits forever
until it times out.


## Stdio JSON-RPC framing

```text
Host  ──(stdin, 1 JSON line + \n)──►  {"jsonrpc":"2.0","id":1,"method":"ping"}
Host  ◄─(stdout, 1 JSON line + \n)──  {"jsonrpc":"2.0","id":1,"result":{}}
        (logs/errors go to stderr only so stdout stays valid JSON-RPC!)
```

## Step by step

1. Open `app/main.py` and keep any debug `print()` calls directed to `file=sys.stderr`.
2. Loop over `sys.stdin`, stripping whitespace and skipping blank lines.
3. Parse each line with `json.loads()`.
4. If `msg.get("method") == "ping"`, write `{"jsonrpc": "2.0", "id": msg.get("id"), "result": {}}` followed by `\n` and flush `sys.stdout`.

## Try it yourself

```bash
printf '{"jsonrpc":"2.0","id":1,"method":"ping"}\n' | python -m app.main
```

You should see:

```json
{"jsonrpc": "2.0", "id": 1, "result": {}}
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Printing logs to `stdout`** — `print("started")` without `file=sys.stderr` breaks JSON parsing on the client side.
- **Forgetting to flush** — buffered pipes cause timeouts even when your code generated the right response.
- **Pretty-printing JSON with `indent=2`** — MCP stdio framing requires **one** JSON message per line. Never emit multi-line JSON responses.
