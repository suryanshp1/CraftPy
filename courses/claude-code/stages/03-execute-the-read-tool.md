---
order: 3
id: execute-the-read-tool
title: Execute the read tool
difficulty: easy
extension: base
estimate: 20
concepts:
- tool_calls
- tool role messages
- tool_call_id
- file I/O
test: test_03_execute_read.py
hints:
- When `message.get('tool_calls')` is non-empty, append the assistant message verbatim to `messages` first.
- Parse `tc['function']['arguments']` with `json.loads(...)` and read `args['file_path']`.
- "Append a tool result message matching the call ID, then call the LLM again:\n```python\nmessages.append({\n\
  \    \"role\": \"tool\",\n    \"tool_call_id\": tc[\"id\"],\n    \"content\": Path(args[\"file_path\"\
  ]).read_text(encoding=\"utf-8\"),\n})\n```"
ref_files:
- app/main.py
check:
  question: Why must every tool result message include the exact `tool_call_id` from the assistant
    message that requested it?
  options:
    - It pairs each execution output with the exact call that triggered it, which is mandatory when
      the model issues multiple calls in one turn
    - It hashes the file contents for caching
    - It lets the server delete the file afterward
  answer: 0
  explanation: APIs reject orphaned or mismatched `tool_call_id` values, especially during parallel
    tool execution.
---

Now the model can ask you to call `Read`. Your job is to spot the `tool_calls` request, read
the file from disk, send the contents back with the matching `tool_call_id`, and print the
model's follow-up answer.

## Your task

When the LLM responds with `tool_calls` referencing `"Read"`:

1. Append the assistant's message (including its `tool_calls`) to `messages`.
2. Parse `function.arguments` as JSON and read `file_path` as UTF-8 text (return a readable
   error string instead of crashing if the file does not exist).
3. Append a message with `"role": "tool"`, `"tool_call_id": call["id"]`, and
   `"content": <file contents>`.
4. Send the updated `messages` back to `/chat/completions` and print the final reply.

## Message order matters

APIs strictly enforce the pairing between an assistant `tool_calls` message and its `tool`
responses:

```text
[user]      "Read notes.txt and report the secret."
[assistant] tool_calls: [{ id: "call_read_1", function: { name: "Read", arguments: ... } }]
[tool]      tool_call_id: "call_read_1", content: "Line 1\nalpha-bravo-charlie-42\n"
[assistant] "The secret is alpha-bravo-charlie-42."
```

If you drop the assistant message or mismatch `tool_call_id`, real LLM APIs reject the
request with HTTP 400.

## Step by step

1. Write `_exec_read(args)` using `pathlib.Path(args["file_path"]).read_text(encoding="utf-8")`.
2. Catch `Exception` inside `_exec_read` and return `"Error reading ..."` so the model can recover.
3. Append the assistant message, execute the `Read` call, append the `tool` message, and call
   `chat_completion()` again.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Passing `function.arguments` without `json.loads()`** — in Chat Completions, `arguments`
  is always a JSON *string*, not a dictionary.
- **Omitting `tool_call_id`** — the model needs it to match each result to the call that asked
  for it.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 3
python tester.py 3
```

Use `python tester.py -v 3` if you want the full pytest assertion diff.
