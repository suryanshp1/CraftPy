#!/usr/bin/env python3
"""Lightweight offline JSON-RPC 2.0 stdio LSP server for Python (stdlib only).

Supports:
  - initialize / initialized / shutdown / exit
  - textDocument/didOpen & textDocument/didChange (publishes diagnostics)
  - textDocument/definition (same-file + cross-file via AST)
  - textDocument/references (same-file + cross-file via AST)

Uses real LSP Content-Length framing and in-memory document buffers so tests
can verify that clients properly send didOpen/didChange notifications.
"""

from __future__ import annotations

import ast
import json
import sys
import urllib.request
from pathlib import Path
from typing import Any, Optional


def uri_to_path(uri: str) -> Path:
    if uri.startswith("file://"):
        return Path(urllib.request.url2pathname(uri[len("file://") :])).resolve()
    return Path(uri).resolve()


def path_to_uri(path: Path) -> str:
    return path.resolve().as_uri()


def send_message(payload: dict[str, Any]) -> None:
    body = json.dumps(payload).encode("utf-8")
    header = f"Content-Length: {len(body)}\r\n\r\n".encode("ascii")
    sys.stdout.buffer.write(header + body)
    sys.stdout.buffer.flush()


def read_message() -> Optional[dict[str, Any]]:
    headers: dict[str, str] = {}
    while True:
        line = sys.stdin.buffer.readline()
        if not line:
            return None
        if line in (b"\r\n", b"\n"):
            break
        decoded = line.decode("ascii", errors="replace").strip()
        if ":" in decoded:
            k, v = decoded.split(":", 1)
            headers[k.strip().lower()] = v.strip()
    length = int(headers.get("content-length", "0"))
    if length <= 0:
        return None
    data = b""
    while len(data) < length:
        chunk = sys.stdin.buffer.read(length - len(data))
        if not chunk:
            return None
        data += chunk
    return json.loads(data.decode("utf-8"))


def word_at(text: str, line_0: int, col_0: int) -> Optional[str]:
    lines = text.splitlines()
    if line_0 < 0 or line_0 >= len(lines):
        return None
    line = lines[line_0]
    if not line:
        return None
    idx = min(max(col_0, 0), len(line) - 1)
    is_ident = lambda ch: ch.isalnum() or ch == "_"
    if not is_ident(line[idx]):
        if idx > 0 and is_ident(line[idx - 1]):
            idx -= 1
        else:
            return None
    start = idx
    while start > 0 and is_ident(line[start - 1]):
        start -= 1
    end = idx + 1
    while end < len(line) and is_ident(line[end]):
        end += 1
    return line[start:end]


class MiniLSP:
    def __init__(self) -> None:
        self.root_dir: Path = Path.cwd().resolve()
        self.docs: dict[Path, str] = {}
        self.versions: dict[Path, int] = {}

    def _all_python_sources(self) -> dict[Path, str]:
        sources: dict[Path, str] = {}
        if self.root_dir.is_dir():
            for path in sorted(self.root_dir.rglob("*.py")):
                if "__pycache__" in path.parts or ".venv" in path.parts:
                    continue
                resolved = path.resolve()
                try:
                    sources[resolved] = resolved.read_text(encoding="utf-8")
                except Exception:
                    continue
        # In-memory LSP buffers ALWAYS take precedence over disk so stale clients fail!
        for path, text in self.docs.items():
            sources[path] = text
        return sources

    def _document_text(self, path: Path) -> str:
        if path in self.docs:
            return self.docs[path]
        return path.read_text(encoding="utf-8")

    def _compute_diagnostics(self, path: Path, text: str) -> list[dict[str, Any]]:
        diagnostics: list[dict[str, Any]] = []
        try:
            tree = ast.parse(text, filename=str(path))
        except SyntaxError as exc:
            line = max(0, (exc.lineno or 1) - 1)
            col = max(0, (exc.offset or 1) - 1)
            diagnostics.append(
                {
                    "range": {
                        "start": {"line": line, "character": col},
                        "end": {"line": line, "character": col + 1},
                    },
                    "severity": 1,
                    "source": "mini-lsp",
                    "message": f"SyntaxError: {exc.msg}",
                }
            )
            return diagnostics

        # Also check argument-count mismatches for local top-level functions (simple static check)
        funcs: dict[str, tuple[int, int]] = {}
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                args = node.args
                if args.vararg or args.kwarg:
                    continue
                total = len(args.posonlyargs) + len(args.args)
                required = total - len(args.defaults)
                funcs[node.name] = (required, total)

        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                sig = funcs.get(node.func.id)
                if sig is None or node.keywords:
                    continue
                min_args, max_args = sig
                given = len(node.args)
                if given < min_args or given > max_args:
                    line = max(0, node.lineno - 1)
                    col = max(0, node.col_offset)
                    diagnostics.append(
                        {
                            "range": {
                                "start": {"line": line, "character": col},
                                "end": {"line": line, "character": col + len(node.func.id)},
                            },
                            "severity": 1,
                            "source": "mini-lsp",
                            "message": (
                                f"TypeError: '{node.func.id}()' expects "
                                f"{min_args}..{max_args} positional argument(s), got {given}"
                            ),
                        }
                    )
        return diagnostics

    def _publish_diagnostics(self, uri: str, path: Path, text: str) -> None:
        diags = self._compute_diagnostics(path, text)
        send_message(
            {
                "jsonrpc": "2.0",
                "method": "textDocument/publishDiagnostics",
                "params": {"uri": uri, "diagnostics": diags},
            }
        )

    def _find_definitions(self, current_path: Path, symbol: str) -> list[dict[str, Any]]:
        sources = self._all_python_sources()
        # Check current file first, then other workspace files
        ordered = [(current_path, sources.get(current_path, ""))]
        for p, text in sources.items():
            if p != current_path:
                ordered.append((p, text))

        results: list[dict[str, Any]] = []
        for path, text in ordered:
            try:
                tree = ast.parse(text, filename=str(path))
            except SyntaxError:
                continue
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.name == symbol:
                    line = max(0, node.lineno - 1)
                    col = max(0, node.col_offset)
                    results.append(
                        {
                            "uri": path_to_uri(path),
                            "range": {
                                "start": {"line": line, "character": col},
                                "end": {"line": line, "character": col + len(symbol)},
                            },
                        }
                    )
            if results:
                break
        return results

    def _find_references(self, symbol: str, include_decl: bool) -> list[dict[str, Any]]:
        sources = self._all_python_sources()
        results: list[dict[str, Any]] = []
        for path, text in sources.items():
            try:
                tree = ast.parse(text, filename=str(path))
            except SyntaxError:
                continue
            for node in ast.walk(tree):
                if include_decl and isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    if node.name == symbol:
                        line = max(0, node.lineno - 1)
                        col = max(0, node.col_offset)
                        results.append(
                            {
                                "uri": path_to_uri(path),
                                "range": {
                                    "start": {"line": line, "character": col},
                                    "end": {"line": line, "character": col + len(symbol)},
                                },
                            }
                        )
                elif isinstance(node, ast.Name) and node.id == symbol:
                    line = max(0, node.lineno - 1)
                    col = max(0, node.col_offset)
                    results.append(
                        {
                            "uri": path_to_uri(path),
                            "range": {
                                "start": {"line": line, "character": col},
                                "end": {"line": line, "character": col + len(symbol)},
                            },
                        }
                    )
                elif isinstance(node, ast.Attribute) and node.attr == symbol:
                    line = max(0, node.lineno - 1)
                    col = max(0, node.col_offset)
                    results.append(
                        {
                            "uri": path_to_uri(path),
                            "range": {
                                "start": {"line": line, "character": col},
                                "end": {"line": line, "character": col + len(symbol)},
                            },
                        }
                    )
        results.sort(key=lambda r: (r["uri"], r["range"]["start"]["line"], r["range"]["start"]["character"]))
        return results

    def handle(self, msg: dict[str, Any]) -> bool:
        method = msg.get("method")
        req_id = msg.get("id")
        params = msg.get("params") or {}

        if method == "initialize":
            root_uri = params.get("rootUri")
            if root_uri:
                self.root_dir = uri_to_path(root_uri)
            send_message(
                {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "capabilities": {
                            "textDocumentSync": 1,  # Full content sync
                            "definitionProvider": True,
                            "referencesProvider": True,
                        },
                        "serverInfo": {"name": "mini-lsp", "version": "1.0.0"},
                    },
                }
            )
            return True

        if method == "initialized":
            return True

        if method == "textDocument/didOpen":
            td = params.get("textDocument") or {}
            uri = td.get("uri", "")
            text = td.get("text", "")
            if uri:
                path = uri_to_path(uri)
                self.docs[path] = text
                self.versions[path] = int(td.get("version", 1))
                self._publish_diagnostics(uri, path, text)
            return True

        if method == "textDocument/didChange":
            td = params.get("textDocument") or {}
            uri = td.get("uri", "")
            changes = params.get("contentChanges") or []
            if uri and changes:
                path = uri_to_path(uri)
                text = changes[-1].get("text", "")
                self.docs[path] = text
                self.versions[path] = int(td.get("version", self.versions.get(path, 0) + 1))
                self._publish_diagnostics(uri, path, text)
            return True

        if method == "textDocument/definition":
            uri = (params.get("textDocument") or {}).get("uri", "")
            pos = params.get("position") or {}
            path = uri_to_path(uri)
            text = self._document_text(path)
            sym = word_at(text, int(pos.get("line", 0)), int(pos.get("character", 0)))
            result = self._find_definitions(path, sym) if sym else []
            send_message({"jsonrpc": "2.0", "id": req_id, "result": result})
            return True

        if method == "textDocument/references":
            uri = (params.get("textDocument") or {}).get("uri", "")
            pos = params.get("position") or {}
            include_decl = bool((params.get("context") or {}).get("includeDeclaration", True))
            path = uri_to_path(uri)
            text = self._document_text(path)
            sym = word_at(text, int(pos.get("line", 0)), int(pos.get("character", 0)))
            result = self._find_references(sym, include_decl) if sym else []
            send_message({"jsonrpc": "2.0", "id": req_id, "result": result})
            return True

        if method == "shutdown":
            send_message({"jsonrpc": "2.0", "id": req_id, "result": None})
            return True

        if method == "exit":
            return False

        if req_id is not None:
            send_message({"jsonrpc": "2.0", "id": req_id, "result": None})
        return True


def main() -> None:
    server = MiniLSP()
    while True:
        msg = read_message()
        if msg is None:
            break
        if not server.handle(msg):
            break


if __name__ == "__main__":
    main()
