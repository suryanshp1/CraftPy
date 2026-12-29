---
order: 17
id: keep-the-analysis-current
title: Keep the analysis current
difficulty: medium
extension: lsp
estimate: 25
concepts:
- textDocument/didChange
- document versions
- cache invalidation
test: test_17_keep_current.py
hints:
- Track both `_doc_versions[uri]` and `_doc_texts[uri]` inside `LSPClient`.
- 'Whenever disk text differs from `_doc_texts[uri]`, increment the version and send `textDocument/didChange`
  with `contentChanges: [{''text'': text}]`.'
- Call `sync_file()` both after every `Write` tool call and before every `LSP` query.
ref_files:
- app/main.py
check:
  question: After your agent edits a file on disk, why does the LSP server keep returning stale
    definitions until you send `didChange`?
  options:
    - LSP servers analyze their in-memory synchronized document buffer keyed by monotonically
      increasing `version` integers
    - Operating systems forbid reading modified files twice
    - JSON-RPC caches responses forever across restarts
  answer: 0
  explanation: Forgetting `didChange` (or forgetting to increment `version`) makes the agent reason
    about yesterday code.
---

LSP servers cache parsed ASTs in memory. If your agent edits `service.py` on disk without
telling the server, the next `goToDefinition` or `findReferences` call returns **stale line
numbers** from the old version of the file!

## Your task

Keep the LSP server synchronized with every file change:

1. Track each opened document's `version` integer and last sent `text`.
2. In `sync_file(file_path)`:
   - If the URI has not been opened yet → send `textDocument/didOpen` with `version: 1`.
   - If the URI *is* open and its disk contents changed → increment `version` and send
     `textDocument/didChange` with full content sync:
     ```json
     {
       "textDocument": {"uri": "<uri>", "version": 2},
       "contentChanges": [{"text": "<updated file text>"}]
     }
     ```
3. Call `sync_file()` after every `Write` tool call **and** at the start of every `LSP` tool
   execution (so even edits made via `Bash` stay current).

## Why full content sync?

Our server advertises `textDocumentSync: 1` (Full). Sending the full file text on `didChange`
is dramatically simpler and avoids line/UTF-16 offset drift bugs while still keeping the LSP
cache 100% accurate.

## Step by step

1. Add `_doc_versions` and `_doc_texts` dicts to `LSPClient`.
2. Update `sync_file()` to emit `didChange` whenever `text != self._doc_texts.get(uri)`.
3. Call `self.lsp.sync_file(str(path))` inside `_exec_write()`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Re-sending `didOpen` for an already-open document** — violates the LSP spec; use
  `didChange` with a strictly increasing `version` number.
- **Forgetting to update `_doc_texts[uri]`** — causes redundant `didChange` notifications on
  every query.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 17
python tester.py 17
```

Use `python tester.py -v 17` if you want the full pytest assertion diff.
