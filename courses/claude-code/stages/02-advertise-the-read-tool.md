---
order: 2
id: advertise-the-read-tool
title: Advertise the read tool
difficulty: easy
extension: base
estimate: 15
concepts:
- tool calling
- JSON Schema
- function definitions
test: test_02_advertise_read.py
hints:
- Add a `tools` array to the JSON payload sent to `/chat/completions`.
- 'Each tool has `{"type": "function", "function": {"name": ..., "description": ..., "parameters": ...}}`.'
- "```python\nREAD_TOOL = {\n    \"type\": \"function\",\n    \"function\": {\n        \"name\": \"Read\"\
  ,\n        \"description\": \"Read and return the UTF-8 contents of a file.\",\n        \"parameters\"\
  : {\n            \"type\": \"object\",\n            \"properties\": {\n                \"file_path\"\
  : {\"type\": \"string\", \"description\": \"Path to the file to read.\"}\n            },\n         \
  \   \"required\": [\"file_path\"],\n        },\n    },\n}\n```"
ref_files:
- app/main.py
check:
  question: Why does the quality of a tool description and JSON Schema directly affect agent accuracy?
  options:
    - The model only sees the advertised schema and description when deciding WHICH tool to call and
      HOW to populate arguments
    - The API uses the description as a password header
    - Schemas are stripped before reaching the language model
  answer: 0
  explanation: Clear parameter descriptions and strict `required` fields dramatically reduce
    hallucinated paths and malformed tool calls.
---

A plain LLM can only talk — it cannot inspect your repository. To let it take actions, you
pass a list of **tool definitions** in every request so the model knows what functions exist
and what JSON arguments each expects.

## Your task

Include a `tools` field in your `/chat/completions` request payload containing the `Read`
function tool with:

- `name`: `"Read"`
- `description`: a concise description of reading a file
- `parameters`: a JSON Schema `object` with required string property `file_path`

Continue printing the assistant's reply when no tool calls are returned.

## How tool schemas work

LLMs do not execute code. Instead, you advertise a contract using JSON Schema:

```json
{
  "type": "function",
  "function": {
    "name": "Read",
    "description": "Read and return the UTF-8 contents of a file.",
    "parameters": {
      "type": "object",
      "properties": {
        "file_path": {
          "type": "string",
          "description": "Path to the file to read."
        }
      },
      "required": ["file_path"]
    }
  }
}
```

When the model decides it needs a file, it replies with a structured `tool_calls` array
instead of plain text — which you will execute in the next stage.

## Step by step

1. Define `READ_TOOL` as a module-level dictionary matching the schema above.
2. Add a `tools` parameter to `chat_completion(messages, tools, ...)`.
3. Include `"tools": tools` in the POST payload when `tools` is non-empty.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Putting `name` at the top level** — Chat Completions nests `name`, `description`, and
  `parameters` under `"function"`.
- **Forgetting `"required": ["file_path"]`** — without it, models may omit the path.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 2
python tester.py 2
```

Use `python tester.py -v 2` if you want the full pytest assertion diff.
