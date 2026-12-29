---
order: 11
id: list-and-read-resources
title: List and read resources
difficulty: medium
extension: base
estimate: 35
concepts:
- MCP resources
- file:// URIs
- URL decoding
- MIME types
test: test_11_resources.py
hints:
- 'Declare `"resources": {}` inside `capabilities` in your `initialize` response.'
- Reuse `_iter_safe_files(self.root)` to build `resources/list` with `uri` (`f"file:///{quote(rel, safe='/')}"`),
  `name` (`rel`), and `mimeType`.
- In `resources/read`, parse the URI with `urllib.parse.urlparse()`, require `scheme == 'file'`, **then**
  `unquote()` the path before passing it to `_safe_resolve()`! Otherwise `file:///..%2Fsecret.txt` could
  trick a naive check.
- Return `-32602` for missing/invalid URIs, wrong schemes, or path traversal. Return `-32002` (`Resource
  not found`) when a valid `file://` URI inside `--root` does not exist.
- "```python\nparsed = urlparse(uri)\nif parsed.scheme != \"file\" or parsed.netloc not in (\"\", \"localhost\"\
  ):\n    return jsonrpc_error(req_id, INVALID_PARAMS, f\"Unsupported resource URI: {uri}\")\nrel = unquote(parsed.path).lstrip(\"\
  /\")\nreal = self._safe_resolve(rel)\nif real is None:\n    return jsonrpc_error(req_id, INVALID_PARAMS,\
  \ f\"Resource path escapes shared root: {uri}\")\nif not os.path.isfile(real):\n    return jsonrpc_error(req_id,\
  \ -32002, f\"Resource not found: {uri}\")\n```"
ref_files:
- app/main.py
check:
  question: Conceptually, when should an MCP server expose data as a Resource instead of a Tool?
  options:
    - Resources are application-controlled, URI-addressed read-only context (like files or logs);
      Tools are model-invoked actions that may take parameters or cause side effects
    - Resources can only store binary images
    - Tools cannot read local files
  answer: 0
  explanation: Separating passive context (resources) from executable actions (tools) helps hosts
    apply clearer permissions and caching.
---

Tools are actions an AI model *executes*. **Resources** are read-only data a host or model
*reads* directly by URI — files, database schemas, documentation, or live status snapshots.

## Your task

1. Advertise **`"resources": {}`** inside `capabilities` in your `initialize` response.
2. Implement **`resources/list`** returning `{"resources": [...]}` for every safe file inside `--root` (recursively, sorted, skipping hidden dirs and symlinks that escape `--root`):
   - `uri`: `file:///<url-encoded-relative-posix-path>` (e.g. `file:///docs/note.txt`)
   - `name`: relative POSIX path (e.g. `docs/note.txt`)
   - `mimeType`: guessed MIME type (e.g. `text/markdown`, `text/plain`, `application/json`)
3. Implement **`resources/read`** accepting `params = {"uri": "file:///..."}`:
   - Reject missing/invalid `uri`, non-`file://` schemes (e.g. `http://...`), and any traversal attempt (including URL-encoded `..%2F`) with **`-32602`**.
   - Reject nonexistent files inside `--root` with **`-32002`** (`Resource not found`).
   - Otherwise return:

```json
{
  "contents": [
    {
      "uri": "file:///README.md",
      "mimeType": "text/markdown",
      "text": "# Demo\n"
    }
  ]
}
```

## What you need to know

**Decode BEFORE validating!** An attacker sends `file:///..%2Fsecret.txt`. If you check for
`..` before calling `urllib.parse.unquote()`, you won't see it — then the OS opens the parent
directory. Always run `unquote()` first, then resolve with `os.path.realpath()` and verify
with `os.path.commonpath()`.

Note on error code `-32002`: in the official MCP specification, `-32002` is `Resource not
found` (and servers also use it for lifecycle errors before initialization). Because the
request context is completely different (`resources/read` after initialization), clients can
always tell the two apart by method name and message text.

## Step by step

1. Add `"resources": {}` to `capabilities` in `_handle_initialize()`.
2. Implement `guess_mime(path)` using a small extension map with `mimetypes.guess_type()` fallback.
3. Implement `_handle_resources_list()` reusing `_iter_safe_files()`.
4. Implement `_handle_resources_read()` with `urlparse`, `unquote`, `_safe_resolve`, and UTF-8 reading.

## Try it yourself

```bash
printf '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"cli","version":"1.0"}}}\n{"jsonrpc":"2.0","method":"notifications/initialized"}\n{"jsonrpc":"2.0","id":2,"method":"resources/list"}\n' | python -m app.main --root .
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Checking `".." in uri` before `unquote()`** — misses URL-encoded traversal (`%2e%2e%2f`).
- **Exposing symlinks in `resources/list`** — reuse `_iter_safe_files()` so escaping symlinks are never even advertised.
- **Returning `{"text": "..."}` instead of `{"contents": [{"uri": ..., "mimeType": ..., "text": ...}]}`** — MCP expects the `contents` array.
