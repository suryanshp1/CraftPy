---
order: 1
id: communicate-with-the-llm
title: Communicate with the LLM
difficulty: very_easy
extension: base
estimate: 15
concepts:
- HTTP
- JSON
- OpenAI-compatible API
- environment variables
test: test_01_communicate.py
hints:
- Build the URL from `os.environ.get('OPENAI_BASE_URL', 'https://openrouter.ai/api/v1').rstrip('/') +
  '/chat/completions'`.
- 'Send a `POST` with `Content-Type: application/json` and `Authorization: Bearer <OPENAI_API_KEY>` using
  `urllib.request.Request`.'
- "```python\npayload = {\n    \"model\": os.environ.get(\"MODEL\", \"anthropic/claude-haiku-4.5\"),\n\
  \    \"messages\": [{\"role\": \"user\", \"content\": args.prompt}],\n}\nreq = urllib.request.Request(\n\
  \    f\"{base_url}/chat/completions\",\n    data=json.dumps(payload).encode(\"utf-8\"),\n    headers={\n\
  \        \"Content-Type\": \"application/json\",\n        \"Authorization\": f\"Bearer {api_key}\",\n\
  \    },\n    method=\"POST\",\n)\nwith urllib.request.urlopen(req, timeout=60) as resp:\n    data =\
  \ json.loads(resp.read().decode(\"utf-8\"))\nprint(data[\"choices\"][0][\"message\"][\"content\"])\n\
  ```"
ref_files:
- app/main.py
check:
  question: What makes a coding agent loop different from a single LLM completion call?
  options:
  - It always uses a larger model
  - It repeatedly calls the model, executes requested tool calls, appends tool results, and stops only
    when no more tools are requested
  - It bypasses JSON parsing
  answer: 1
  explanation: The core agent loop cycles `model -> tool_calls -> execute -> append tool outputs -> model`
    until a final text answer is produced.
---

Every AI coding agent starts with the simplest possible building block: sending a prompt to a
language model over HTTP and printing its reply.

In this course you use only Python's standard library — no SDKs required. Talking directly to
an **OpenAI-compatible `/chat/completions`** endpoint means your agent works seamlessly with
OpenRouter, OpenAI, Ollama, vLLM, and the offline mock server bundled with the tests.

## Your task

Make `python -m app.main -p "<prompt>"`:

1. Read `OPENAI_BASE_URL` (default `https://openrouter.ai/api/v1`), `OPENAI_API_KEY`, and
   `MODEL` (default `anthropic/claude-haiku-4.5`) from environment variables.
2. Send a `POST` request to `{OPENAI_BASE_URL}/chat/completions` with:
   - Header `Authorization: Bearer {OPENAI_API_KEY}`
   - Header `Content-Type: application/json`
   - JSON body containing `"model"` and `"messages": [{"role": "user", "content": prompt}]`
3. Parse the JSON response and print `choices[0]["message"]["content"]` to stdout.

## What you need to know

A minimal Chat Completions request looks like this:

```json
{
  "model": "anthropic/claude-haiku-4.5",
  "messages": [
    {"role": "user", "content": "Say hello briefly."}
  ]
}
```

And the server responds with:

```json
{
  "choices": [
    {
      "message": {"role": "assistant", "content": "Hello!"}
    }
  ]
}
```

## Step by step

1. Open `app/main.py` and keep the existing `argparse` flags (`-p`, `--skills-dir`, `--lsp-cmd`).
2. Write a helper `chat_completion(messages, base_url, api_key, model)` using `urllib.request`.
3. Strip any trailing slash from `OPENAI_BASE_URL` before appending `/chat/completions`.
4. Print the assistant's reply text to stdout.

## Try it yourself

Run the offline tester:

```bash
python tester.py
```

Or try it against a real provider:

```bash
export OPENAI_BASE_URL=https://openrouter.ai/api/v1
export OPENAI_API_KEY=your-key-here
python -m app.main -p "Explain HTTP in one sentence."
```

## Common mistakes

- **Double slash in the URL** (`.../v1//chat/completions`) — always call `.rstrip("/")` on
  `OPENAI_BASE_URL`.
- **Missing `Bearer ` prefix** — the header must be `Authorization: Bearer <key>`, not just
  the raw key.
- **Printing debug logs to stdout** — the tester compares stdout directly against the model's
  reply. Write any debug logs to `sys.stderr`.
