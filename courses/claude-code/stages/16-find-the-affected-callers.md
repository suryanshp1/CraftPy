---
order: 16
id: find-the-affected-callers
title: Find the affected callers
difficulty: easy
extension: lsp
estimate: 15
concepts:
- textDocument/references
- impact analysis
- refactoring
test: test_16_find_references.py
hints:
- 'Send `textDocument/references` with `context: {''includeDeclaration'': True}`.'
- Reuse your `_format_locations()` helper from Stage 15 to output one `path:line:col` per line.
ref_files:
- app/main.py
check:
  question: Why is `textDocument/references` usually more reliable than `grep` when refactoring a symbol?
  options:
    - LSP resolves scope, imports, and types semantically instead of matching every comment, string
      literal, or unrelated function with the same name
    - "`grep` cannot search more than one directory"
    - LSP works without parsing the source files
  answer: 0
  explanation: Combining fast text search for discovery with LSP references for refactoring catches
    real callers and skips noise.
---

Before changing a function signature, a careful engineer asks: *"Who calls this?"*
`findReferences` gives the agent that exact cross-file impact list in a single tool call.

## Your task

Handle `operation == "findReferences"` in your `LSP` tool:

1. Ensure the file is synced with the LSP server.
2. Send a `textDocument/references` request with:
   ```json
   {
     "textDocument": {"uri": "<file uri>"},
     "position": {"line": <line - 1>, "character": <character - 1>},
     "context": {"includeDeclaration": true}
   }
   ```
3. Format and return all matching locations as 1-based `path:line:col` lines.

## Step by step

1. Add the `if operation == "findReferences":` branch inside `LSPClient.execute()`.
2. Reuse `self._format_locations(result)` — `definition` and `references` share the exact
   same `Location` shape.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Forgetting `"context": {"includeDeclaration": True}`** — strict LSP servers reject
  `textDocument/references` requests without the `context` object.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 16
python tester.py 16
```

Use `python tester.py -v 16` if you want the full pytest assertion diff.
