---
order: 4
id: implement-the-agent-loop
title: Implement the agent loop
difficulty: medium
extension: base
estimate: 25
concepts:
- agent loop
- parallel tool calls
- termination
- safety caps
test: test_04_agent_loop.py
hints:
- Wrap the call-model → execute-tools sequence in a `for _ in range(MAX_TURNS):` loop.
- Handle *every* entry in `message['tool_calls']`, not just index 0.
- Return `message.get('content') or ''` as soon as `tool_calls` is empty or missing.
ref_files:
- app/main.py
check:
  question: Why does every production agent loop include a maximum iteration cap?
  options:
    - To prevent runaway token spend and infinite loops when a model repeatedly calls a failing tool
      without making progress
    - Because Python while-loops cannot exceed 10 turns
    - To force the model to switch to a smaller temperature
  answer: 0
  explanation: Bounded loops turn stuck tool-retry cycles into clean, observable errors instead of
    unbounded bills.
---

A single tool call is just a smart autocomplete. What makes Claude Code an **agent** is the
loop: keep calling the model and executing every tool call it asks for until it decides it is
done and returns plain text.

## Your task

Replace single-step tool execution with a loop:

1. Call `/chat/completions` with the full conversation history (`messages`) and `tools`.
2. Append the assistant message to `messages`.
3. If `tool_calls` is empty or absent, return `message.get("content") or ""` and exit.
4. Otherwise, iterate through **all** items in `tool_calls` (models often request multiple
   reads in parallel), execute each one, and append a `role: "tool"` message for each.
5. Repeat, guarded by a `MAX_TURNS` cap (e.g. `20`) so a confused model cannot loop forever.

## The entire core of an AI agent

```text
           ┌───────────────────────────────────┐
           ▼                                   │
   call /chat/completions                      │
           │                                   │
     tool_calls? ── yes ──► execute every call │
           │                 & append results ─┘
           no
           ▼
   print final reply
```

That diagram is the heart of Claude Code, Cursor Agent, Codex CLI, and OpenCode. Everything
else in this course plugs into this loop.

## Step by step

1. Extract your loop into a function or method `_run_loop(messages, tools)`.
2. Iterate `for tc in tool_calls:` instead of indexing `tool_calls[0]`.
3. Add `MAX_TURNS = 20` and raise a clear `RuntimeError` if exceeded.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Only executing `tool_calls[0]`** — when the model emits two parallel `Read` calls, the
  second call gets dropped and the conversation history becomes invalid.
- **Losing earlier tool messages** — always append to `messages` in place rather than building
  a fresh list on every turn.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 4
python tester.py 4
```

Use `python tester.py -v 4` if you want the full pytest assertion diff.
