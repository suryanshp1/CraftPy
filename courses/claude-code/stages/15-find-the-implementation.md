---
order: 15
id: find-the-implementation
title: Find the implementation
difficulty: medium
extension: lsp
estimate: 25
concepts:
- textDocument/definition
- 0-based vs 1-based coordinates
- file URIs
test: test_15_find_definition.py
hints:
- 'Convert 1-based tool coordinates to 0-based LSP coordinates: `line - 1`, `character - 1`.'
- Send `textDocument/didOpen` before querying so the server knows the file contents.
- Format returned `Location` objects back into 1-based `path:line:col` strings.
ref_files:
- app/main.py
check:
  question: What subtle off-by-one bug commonly breaks `textDocument/definition` calls built from
    editor line/column numbers?
  options:
    - LSP uses 0-based line and character coordinates, while human stack traces and editors display
      1-based numbers
    - URIs must omit the `file://` scheme
    - Columns are counted from right to left
  answer: 0
  explanation: Sending 1-based coordinates lands on the wrong line/token — convert cleanly at the
    boundary of your LSP tool.
---

When the agent sees a call like `calculate_tax(total)` in `caller.py`, guessing which file
defines it wastes turns. `goToDefinition` asks the LSP server directly and jumps straight to
the exact file and line.

## Your task

Handle `operation == "goToDefinition"` in your `LSP` tool:

1. Convert `file_path` to a `file://` URI via `Path(file_path).resolve().as_uri()`.
2. Ensure the file is opened in the LSP session (`textDocument/didOpen`).
3. Send a `textDocument/definition` JSON-RPC request with 0-based position:
   ```json
   {
     "textDocument": {"uri": "file:///.../caller.py"},
     "position": {"line": 3, "character": 14}
   }
   ```
4. Convert the returned `Location` (or list of `Location`s / `LocationLink`s) back to
   **1-based** `path:line:col` text so the model can read the target file immediately.

## Watch the indexing!

| Layer | First line | First column |
|---|---|---|
| Humans, compilers, our `LSP` tool | `1` | `1` |
| LSP JSON-RPC wire protocol | `0` | `0` |

Always subtract `1` on the way **in** to LSP and add `1` on the way **out**.

## Step by step

1. Implement `sync_file(file_path)` to send `textDocument/didOpen` on first sight.
2. Implement `_format_locations(result)` handling both single dicts and lists.
3. Dispatch `operation == "goToDefinition"` in `LSPClient.execute()`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Off-by-one line numbers** — returning `math_utils.py:2:0` instead of `math_utils.py:3:1`.
- **Passing raw relative paths instead of `file://` URIs** — LSP servers require RFC 3986
  `file://` URIs.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 15
python tester.py 15
```

Use `python tester.py -v 15` if you want the full pytest assertion diff.
