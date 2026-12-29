---
order: 7
id: search-the-shared-folder
title: Search the shared folder
difficulty: easy
extension: base
estimate: 30
concepts:
- argparse
- path traversal defense
- symlinks
- os.walk
test: test_07_search_folder.py
hints:
- Parse `--root` with `argparse` (default `"."`) and store `self.root = os.path.realpath(root)`.
- To stop `../` escapes AND prefix collisions like `/tmp/shared-secret`, use `os.path.commonpath([self.root,
  candidate]) == self.root` — not `startswith()`.
- Walk with `os.walk(base_dir, followlinks=False)` and verify `os.path.realpath(full)` stays inside `self.root`
  before reading every file.
- 'If `subdir` escapes `--root` (like `".."`) or does not exist, return a normal MCP result with `"isError":
  True` and a clear text message.'
- "```python\ndef _safe_resolve(self, rel_path: str) -> str | None:\n    if \"\\x00\" in rel_path or os.path.isabs(rel_path):\n\
  \        return None\n    candidate = os.path.realpath(os.path.join(self.root, rel_path))\n    try:\n\
  \        if os.path.commonpath([self.root, candidate]) != self.root:\n            return None\n    except\
  \ ValueError:\n        return None\n    return candidate\n```"
ref_files:
- app/main.py
check:
  question: When defending a file-search tool against path traversal, why is `startswith(root)` on
    un-resolved paths vulnerable?
  options:
    - Symlinks, `../`, and sibling prefixes like `/tmp/shared_secret` bypass naive string prefix
      checks; resolve paths and use `is_relative_to()`
    - os.walk already blocks all symlinks by default
    - Only Windows supports relative paths
  answer: 0
  explanation: "`Path(candidate).resolve().is_relative_to(root.resolve())` eliminates prefix
    collisions and symlink escapes."
---

Echoing strings proves the plumbing works. Now let's give your server a real tool that AI
assistants actually use: searching text files inside a shared workspace folder — safely.

## Your task

1. Accept a `--root <shared_folder>` command-line flag via `argparse` (defaulting to `.`).
2. Add a **`search_files`** tool to `TOOLS` (so `tools/list` advertises it):
   - `query` (`string`, `minLength: 1`, required) — case-insensitive substring to search for.
   - `subdir` (`string`, optional) — relative subdirectory inside `--root` to limit the search.
3. Implement `search_files` in `tools/call`:
   - Walk UTF-8 text files under `--root` (or `subdir` if provided) in sorted order.
   - Skip hidden directories (starting with `.`) and skip binary/unreadable files cleanly.
   - Collect matches formatted as `<relative/posix/path>:<line_number>: <line>` (or a friendly `"No matches found..."` message if empty).
   - **Never escape `--root`**:
     - Skip any symlink whose real target lies outside `--root`.
     - If `subdir` tries to escape `--root` (e.g. `..` or an absolute path) or doesn't exist, return `{"content": [{"type": "text", "text": "..."}], "isError": True}`.

## What you need to know

**Why `startswith()` isn't enough.** Suppose `--root` is `/tmp/shared` and a sibling folder is
`/tmp/shared-secret`. The string `"/tmp/shared-secret/key.txt".startswith("/tmp/shared")`
evaluates to **`True`**! `os.path.commonpath([root, candidate]) == root` compares path
*components*, not raw characters, so it blocks both `..` traversal and prefix collisions.

**Why `os.path.realpath()` matters.** A symlink `/tmp/shared/link.txt -> /etc/passwd` looks
harmless until you resolve it. Always check `commonpath` on the **resolved** path.

## Step by step

1. Parse `--root` in `main()` with `argparse` and pass it into `McpServer(args.root)`.
2. Store `self.root = os.path.realpath(root)`.
3. Write `_safe_resolve(rel_path)` and `_iter_safe_files(base_dir)` helpers.
4. Register `search_files` in `TOOLS` and dispatch it in `_handle_tools_call()`.

## Try it yourself

```bash
mkdir -p /tmp/mcp-demo/notes
echo "hello from demo" > /tmp/mcp-demo/notes/hi.txt
printf '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"cli","version":"1.0"}}}\n{"jsonrpc":"2.0","method":"notifications/initialized"}\n{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"search_files","arguments":{"query":"hello"}}}\n' | python -m app.main --root /tmp/mcp-demo
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using `str.startswith(self.root)`** — vulnerable to sibling-prefix bypasses (`/tmp/root` vs `/tmp/root2`).
- **Returning Windows backslashes** — normalize relative paths with `.replace(os.sep, "/")` so results match across operating systems.
- **Crashing on binary files** — catch `(OSError, UnicodeDecodeError)` while reading files.
