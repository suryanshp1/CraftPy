---
order: 12
id: serve-a-prompt-template
title: Serve a prompt template
difficulty: medium
extension: base
estimate: 25
concepts:
- MCP prompts
- argument substitution
- prompt discovery
test: test_12_prompts.py
hints:
- 'Declare `"prompts": {}` inside `capabilities` in your `initialize` response.'
- 'Define a `PROMPTS` list containing `summarize_file` with arguments `path` (`required: True`) and `style`
  (`required: False`).'
- In `prompts/get`, validate `params`, `name`, unknown prompt, `arguments` type (`dict`), and required/string
  argument checks — return `-32602` on any failure.
- 'When optional `style` is omitted, default it to `''brief''`, then return `{"description": ..., "messages":
  [{"role": "user", "content": {"type": "text", "text": ...}}]}`.'
- "```python\nif name == \"summarize_file\":\n    file_path = raw_args[\"path\"]\n    style = raw_args.get(\"\
  style\", \"brief\")\n    text = f\"Please provide a {style} summary of the file '{file_path}'.\"\nreturn\
  \ jsonrpc_result(req_id, {\n    \"description\": prompt[\"description\"],\n    \"messages\": [\n   \
  \     {\"role\": \"user\", \"content\": {\"type\": \"text\", \"text\": text}}\n    ],\n})\n```"
ref_files:
- app/main.py
check:
  question: Why must a stdio MCP server send all debug logging to stderr instead of stdout?
  options:
    - Stdout IS the JSON-RPC transport stream; a single stray print() corrupts framing and breaks
      the client parser
    - Python buffers stderr faster than stdout
    - Clients only display messages written to stderr
  answer: 0
  explanation: Over stdio, stdout belongs exclusively to protocol frames — every diagnostic log line
    must go to stderr.
---

You have now built two of MCP's three core primitives: **tools** and **resources**. The third
is **prompts** — reusable, parameterized message templates that hosts expose as slash commands
or quick actions.

## Your task

1. Advertise **`"prompts": {}`** inside `capabilities` in your `initialize` response.
2. Implement **`prompts/list`** returning `{"prompts": [...]}` containing at least `summarize_file`:
   - `name`: `"summarize_file"`
   - `description`: `"Summarize a file from the shared folder."`
   - `arguments`:
     - `{"name": "path", "description": "...", "required": True}`
     - `{"name": "style", "description": "...", "required": False}` (defaults to `"brief"`)
3. Implement **`prompts/get`** accepting `params = {"name": "...", "arguments": {...}}`:
   - Return **`-32602`** if `params` is not a dict, `name` is missing/unknown, `arguments` is not a dict, or any required argument is missing/empty/non-string.
   - Substitute `path` and `style` (defaulting to `"brief"` when omitted) into a `messages` array:

```json
{
  "description": "Summarize a file from the shared folder.",
  "messages": [
    {
      "role": "user",
      "content": {
        "type": "text",
        "text": "Please provide a detailed summary of the file 'docs/report.md'."
      }
    }
  ]
}
```

## What you need to know

Notice the difference between `tools/call` and `prompts/get`:

- `tools/call` returns `content` as a **list** of blocks (`[{"type": "text", ...}]`).
- `prompts/get` returns `messages`, where each message has a `role` (`"user"` or `"assistant"`) and a **single** `content` block object (`{"type": "text", "text": "..."}`).

Getting that shape right means real MCP clients can drop your prompt messages straight into
their chat history.

## Step by step

1. Add `"prompts": {}` to `capabilities` in `_handle_initialize()`.
2. Add a `PROMPTS` list (with `summarize_file` and optionally another prompt like `explain_topic`) and `PROMPTS_BY_NAME` lookup map.
3. Add `prompts/list` and `prompts/get` handlers to `_dispatch()` (already gated behind `self.initialized`!).
4. Run the full test suite to verify all 12 stages pass together.

## Try it yourself

```bash
printf '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"cli","version":"1.0"}}}\n{"jsonrpc":"2.0","method":"notifications/initialized"}\n{"jsonrpc":"2.0","id":2,"method":"prompts/list"}\n{"jsonrpc":"2.0","id":3,"method":"prompts/get","params":{"name":"summarize_file","arguments":{"path":"README.md","style":"detailed"}}}\n' | python -m app.main
```

## Run the tests

```bash
python tester.py --all
```

Congratulations — you built a complete, dependency-free MCP server speaking real JSON-RPC 2.0
over stdio!

## Common mistakes

- **Wrapping `message["content"]` in a list** — in `prompts/get`, `message.content` is a single object, not a list.
- **Forgetting the default value for optional `style`** — omitting `style` should produce `"brief"`, not `None` or a `KeyError`.
- **Not validating non-string argument values** — reject `{"path": 123}` with `-32602` rather than silently coercing `123` to `"123"`.
