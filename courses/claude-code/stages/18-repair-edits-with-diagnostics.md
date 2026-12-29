---
order: 18
id: repair-edits-with-diagnostics
title: Repair edits with diagnostics
difficulty: medium
extension: lsp
estimate: 25
concepts:
- publishDiagnostics
- feedback loops
- self-repair
test: test_18_repair_diagnostics.py
hints:
- Capture `textDocument/publishDiagnostics` notifications in your reader thread keyed by `params['uri']`,
  guarded by a `threading.Condition`.
- After `didOpen`/`didChange` inside `sync_file()`, wait briefly on the condition for `diag_version[uri]`
  to increment.
- In `_exec_write()`, append formatted diagnostics (with 1-based line numbers) to the `Write` tool result
  whenever diagnostics are non-empty.
ref_files:
- app/main.py
check:
  question: Why should the diagnostics repair loop wait for the updated document version (or a
    diagnostics sequence bump) after `didChange`?
  options:
    - Otherwise you immediately read stale diagnostics from before the edit and mistakenly think the
      fix failed or succeeded
    - Because `publishDiagnostics` deletes the edited file
    - Version bumps are only used for syntax highlighting
  answer: 0
  explanation: Matching asynchronous diagnostics notifications to the latest sync prevents race
    conditions in the self-repair loop.
---

This is where everything clicks together: instead of waiting for a user or test suite to
discover a typo, your agent gets **instant LSP diagnostics** right inside the `Write` tool
response and repairs its own mistake on the very next turn.

## Your task

1. In `LSPClient._read_loop()`, handle incoming `textDocument/publishDiagnostics`
   notifications:
   - Store `params["diagnostics"]` keyed by `params["uri"]`.
   - Bump a per-URI diagnostic counter and call `notify_all()` on a `threading.Condition`.
2. When `sync_file()` sends `didOpen` or `didChange` (with `wait_diagnostics=True`), wait
   briefly (e.g. up to `1.0s`) until the diagnostic counter advances.
3. Format diagnostics with **1-based** line/column and severity:
   ```text
   Diagnostics:
   line 2:15 [error] SyntaxError: invalid syntax
   ```
4. Append that block to the `Write` tool result whenever diagnostics are non-empty — and
   omit it when the file is clean so the model knows its fix worked!
5. Also support `operation == "diagnostics"` in the `LSP` tool (returning `"No diagnostics."`
   when clean).

## The self-healing loop

```text
Turn 1: Write("calc.py", broken_code)
          └─► didOpen/didChange ─► publishDiagnostics
        tool result: "Wrote 28 bytes to calc.py\nDiagnostics:\nline 2:15 [error] SyntaxError: ..."

Turn 2: Write("calc.py", fixed_code)
          └─► didChange ─► publishDiagnostics (empty!)
        tool result: "Wrote 29 bytes to calc.py"

Turn 3: "Fixed SyntaxError in calc.py."
```

## Step by step

1. Add `_diag_cond`, `_diagnostics`, and `_diag_versions` to `LSPClient`.
2. Implement `format_diagnostics(diagnostics)`.
3. Update `_exec_write()` to sync with LSP and append diagnostics when present.

## Run the tests

```bash
python tester.py --all
```

Congratulations — you just built a complete, working AI coding agent in pure Python! Swap
`OPENAI_BASE_URL` and `OPENAI_API_KEY` to point it at OpenRouter, OpenAI, or Ollama and watch
it edit real codebases.

## Common mistakes

- **Sleeping a fixed `time.sleep(0.5)`** — slow and flaky. A `threading.Condition` wakes up
  in ~1 ms as soon as `publishDiagnostics` arrives.
- **Forgetting to reset/overwrite diagnostics per URI** — when the server publishes an empty
  list `[]` after a fix, it *must* replace the previous errors for that URI!

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 18
python tester.py 18
```

Use `python tester.py -v 18` if you want the full pytest assertion diff.
