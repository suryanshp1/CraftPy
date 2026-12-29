---
order: 14
id: add-the-lsp-tool
title: Add the LSP tool
difficulty: easy
extension: lsp
estimate: 20
concepts:
- LSP
- JSON-RPC 2.0
- Content-Length framing
- tool schema
test: test_14_add_lsp_tool.py
hints:
- Advertise the `LSP` tool when `--lsp-cmd` is provided.
- 'Define `operation` with `enum: [''goToDefinition'', ''findReferences'', ''diagnostics'']` and `file_path`,
  `line`, `character`.'
- Start the LSP subprocess with `subprocess.Popen(shlex.split(cmd), stdin=PIPE, stdout=PIPE, stderr=PIPE)`
  and send `initialize` + `initialized`.
ref_files:
- app/main.py
check:
  question: Why does LSP stdio framing use a `Content-Length` byte header instead of newline-delimited JSON?
  options:
    - Headers declare the exact UTF-8 byte count so multi-line payloads or non-ASCII characters
      never split mid-message
    - JSON-RPC 2.0 forbids UTF-8 text
    - Newlines are banned inside source files
  answer: 0
  explanation: Always slice `Content-Length` on raw `bytes` (not `str`), because multi-byte UTF-8
    characters differ from `len(str)`.
---

Grep can find text, but it cannot tell a function definition from a comment or resolve
imports across modules. The **Language Server Protocol (LSP)** gives your agent the exact
same semantic intelligence your IDE uses.

## Your task

1. When `--lsp-cmd <cmd>` is passed on the CLI:
   - Launch the LSP server subprocess over stdio (`stdin=PIPE, stdout=PIPE, stderr=PIPE`).
   - Perform the JSON-RPC 2.0 handshake: send `initialize` request, wait for the response,
     then send the `initialized` notification.
   - Advertise the `LSP` tool schema with parameters:
     - `operation` (required string enum): `["goToDefinition", "findReferences", "diagnostics"]`
     - `file_path` (required string): path to the source file
     - `line` (integer): 1-based line number
     - `character` (integer): 1-based column number
2. On exit (inside a `finally:` block), send `shutdown` + `exit` so the server terminates
   cleanly.

## LSP wire framing

Every JSON-RPC message over stdio is preceded by an HTTP-style header:

```text
Content-Length: 92\r\n
\r\n
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"processId":1234,"rootUri":"..."}}
```

Because LSP servers push notifications (like `textDocument/publishDiagnostics`) at any time,
a dedicated daemon reader thread that routes responses by `"id"` and stores notifications
separately keeps your client deadlock-free.

## Step by step

1. Define `LSP_TOOL` matching the schema above.
2. Create an `LSPClient` class with `start()`, `close()`, `request()`, `notify()`, and a
   background `_read_loop()` thread.
3. Advertise `LSP_TOOL` whenever `self.lsp is not None`.

## Run the tests

```bash
python tester.py
```

The test suite automatically passes `--lsp-cmd` pointing to the bundled offline Python AST
LSP server (`tests/mock_lsp.py`) — no `pyright` or `rust-analyzer` installation required.

## Common mistakes

- **Using `json.dumps()` + `\n` without `Content-Length`** — LSP does not use newline
  delimited JSON; the server will hang waiting for headers.
- **Forgetting `shutdown`/`exit` cleanup** — leaves zombie LSP processes behind after errors.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 14
python tester.py 14
```

Use `python tester.py -v 14` if you want the full pytest assertion diff.
