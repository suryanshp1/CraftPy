---
order: 5
id: implement-the-write-tool
title: Implement the write tool
difficulty: easy
extension: base
estimate: 15
concepts:
- tool dispatch
- file creation
- parent directories
test: test_05_write_tool.py
hints:
- Advertise a `Write` tool with required string parameters `file_path` and `content`.
- Call `path.parent.mkdir(parents=True, exist_ok=True)` before writing so nested paths succeed.
- Return a concise confirmation like `f'Wrote {len(data)} bytes to {path}'`.
ref_files:
- app/main.py
check:
  question: What common failure happens if `Write` opens `file_path` directly without creating parent
    directories first?
  options:
    - Writing to a nested path like `src/utils/helper.py` raises FileNotFoundError and wastes an
      extra agent turn
    - Python silently deletes the entire directory
    - UTF-8 encoding fails on empty files
  answer: 0
  explanation: "`Path(file_path).parent.mkdir(parents=True, exist_ok=True)` eliminates an entire class
    of avoidable tool errors."
---

Reading lets the agent understand a codebase; **writing** lets it change one.

## Your task

1. Advertise a `Write` tool in `tools` with required string parameters:
   - `file_path` — path to write
   - `content` — full UTF-8 content to write
2. When the model calls `Write`:
   - Create any missing parent directories (`mkdir(parents=True, exist_ok=True)`).
   - Write the UTF-8 content to `file_path`.
   - Return a short confirmation string (or an error string if writing fails).

## Why full-file writes come first

Coding agents typically expose both `Write` (full file) and `Edit` (targeted search-and-replace).
Implementing `Write` first keeps the dispatch layer small and immediately unlocks creating
new modules, tests, and config files. Later in the LSP extension, `Write` will also trigger
live diagnostic feedback so the model catches mistakes on the very next turn.

## Step by step

1. Add `WRITE_TOOL` alongside `READ_TOOL` and include it in your advertised `tools` list.
2. Add `_exec_write(args)` and wire `if name == "Write":` in your tool dispatcher.
3. Encode with UTF-8 so byte counts and non-ASCII text behave identically across OSes.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Failing on nested directories** — `nested/hello.py` fails with `FileNotFoundError` unless
  you call `path.parent.mkdir(parents=True, exist_ok=True)` first.
- **Returning `None` as tool content** — always return a string in the `tool` message.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 5
python tester.py 5
```

Use `python tester.py -v 5` if you want the full pytest assertion diff.
