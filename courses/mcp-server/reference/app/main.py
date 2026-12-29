"""Reference solution for Build your own MCP server (all 12 stages)."""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
import sys
from typing import Any
from urllib.parse import quote, unquote, urlparse

PARSE_ERROR = -32700
INVALID_REQUEST = -32600
METHOD_NOT_FOUND = -32601
INVALID_PARAMS = -32602
SERVER_NOT_INITIALIZED = -32002
RESOURCE_NOT_FOUND = -32002

SUPPORTED_PROTOCOL_VERSIONS = ("2025-03-26", "2024-11-05")
DEFAULT_PROTOCOL_VERSION = "2025-03-26"
SERVER_INFO = {"name": "byo-mcp-server", "version": "0.1.0"}

TOOLS: list[dict[str, Any]] = [
    {
        "name": "echo",
        "description": "Echo a message back verbatim.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "message": {"type": "string", "description": "Text to echo back."},
            },
            "required": ["message"],
            "additionalProperties": False,
        },
    },
    {
        "name": "search_files",
        "description": "Search UTF-8 text files inside the shared root folder for a case-insensitive substring.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "minLength": 1,
                    "description": "Case-insensitive substring to search for.",
                },
                "subdir": {
                    "type": "string",
                    "description": "Optional relative subdirectory inside the shared root.",
                },
            },
            "required": ["query"],
            "additionalProperties": False,
        },
    },
]
TOOLS_BY_NAME = {t["name"]: t for t in TOOLS}

PROMPTS: list[dict[str, Any]] = [
    {
        "name": "summarize_file",
        "description": "Summarize a file from the shared folder.",
        "arguments": [
            {
                "name": "path",
                "description": "Relative path of the file inside the shared folder.",
                "required": True,
            },
            {
                "name": "style",
                "description": "Summary style, e.g. 'brief' or 'detailed'.",
                "required": False,
            },
        ],
    },
    {
        "name": "explain_topic",
        "description": "Ask for a clear explanation of a technical topic.",
        "arguments": [
            {
                "name": "topic",
                "description": "Concept or topic to explain.",
                "required": True,
            },
        ],
    },
]
PROMPTS_BY_NAME = {p["name"]: p for p in PROMPTS}

INITIALIZED_ONLY_METHODS = frozenset(
    {
        "tools/list",
        "tools/call",
        "resources/list",
        "resources/read",
        "prompts/list",
        "prompts/get",
    }
)

MIME_OVERRIDES = {
    ".md": "text/markdown",
    ".markdown": "text/markdown",
    ".txt": "text/plain",
    ".json": "application/json",
    ".py": "text/x-python",
    ".yaml": "application/yaml",
    ".yml": "application/yaml",
    ".csv": "text/csv",
}


def is_valid_id(value: Any) -> bool:
    if value is None or isinstance(value, str):
        return True
    if isinstance(value, bool):
        return False
    return isinstance(value, (int, float))


def jsonrpc_result(req_id: Any, result: dict[str, Any]) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def jsonrpc_error(req_id: Any, code: int, message: str, data: Any = None) -> dict[str, Any]:
    err: dict[str, Any] = {"code": code, "message": message}
    if data is not None:
        err["data"] = data
    return {"jsonrpc": "2.0", "id": req_id, "error": err}


def guess_mime(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext in MIME_OVERRIDES:
        return MIME_OVERRIDES[ext]
    guessed, _ = mimetypes.guess_type(path)
    return guessed or "text/plain"


def validate_against_schema(arguments: Any, schema: dict[str, Any]) -> str | None:
    """Validate tool arguments against a compact JSON Schema subset.

    Returns an error message string if invalid, or None if valid.
    """
    if not isinstance(arguments, dict):
        return "'arguments' must be a JSON object"

    properties = schema.get("properties", {})
    required = schema.get("required", [])
    additional = schema.get("additionalProperties", True)

    for key in required:
        if key not in arguments:
            return f"Missing required argument: '{key}'"

    if additional is False:
        for key in arguments:
            if key not in properties:
                return f"Unexpected argument: '{key}'"

    for key, value in arguments.items():
        if key not in properties:
            continue
        spec = properties[key]
        expected_type = spec.get("type")
        if expected_type == "string":
            if not isinstance(value, str):
                return f"Argument '{key}' must be a string"
            min_len = spec.get("minLength")
            if min_len is not None and len(value) < min_len:
                return f"Argument '{key}' must have length >= {min_len}"
        elif expected_type == "integer":
            if not isinstance(value, int) or isinstance(value, bool):
                return f"Argument '{key}' must be an integer"
        elif expected_type == "number":
            if not isinstance(value, (int, float)) or isinstance(value, bool):
                return f"Argument '{key}' must be a number"
        elif expected_type == "boolean":
            if not isinstance(value, bool):
                return f"Argument '{key}' must be a boolean"
        elif expected_type == "array":
            if not isinstance(value, list):
                return f"Argument '{key}' must be an array"
        elif expected_type == "object":
            if not isinstance(value, dict):
                return f"Argument '{key}' must be an object"

    return None


class McpServer:
    def __init__(self, root: str) -> None:
        self.root = os.path.realpath(root)
        self.initialize_called = False
        self.initialized = False

    def _safe_resolve(self, rel_path: str) -> str | None:
        """Resolve ``rel_path`` strictly inside ``self.root``, or return None."""
        if "\x00" in rel_path:
            return None
        if os.path.isabs(rel_path) or rel_path.startswith("/") or rel_path.startswith("\\"):
            return None
        candidate = os.path.realpath(os.path.join(self.root, rel_path))
        try:
            if os.path.commonpath([self.root, candidate]) != self.root:
                return None
        except ValueError:
            return None
        return candidate

    def _iter_safe_files(self, base_dir: str) -> list[tuple[str, str]]:
        """Return sorted ``(rel_posix_path, real_abs_path)`` pairs inside ``self.root``."""
        found: list[tuple[str, str]] = []
        for dirpath, dirnames, filenames in os.walk(base_dir, followlinks=False):
            dirnames[:] = sorted(d for d in dirnames if not d.startswith("."))
            for name in sorted(filenames):
                full = os.path.join(dirpath, name)
                real = os.path.realpath(full)
                try:
                    if os.path.commonpath([self.root, real]) != self.root:
                        continue
                except ValueError:
                    continue
                if not os.path.isfile(real):
                    continue
                rel = os.path.relpath(full, self.root).replace(os.sep, "/")
                found.append((rel, real))
        found.sort(key=lambda item: item[0])
        return found

    def handle_line(self, raw_line: str) -> dict[str, Any] | None:
        try:
            msg = json.loads(raw_line)
        except json.JSONDecodeError as exc:
            return jsonrpc_error(None, PARSE_ERROR, f"Parse error: {exc.msg}")

        if not isinstance(msg, dict):
            return jsonrpc_error(None, INVALID_REQUEST, "Invalid Request: message must be a JSON object")

        has_id = "id" in msg
        req_id = msg.get("id")
        if has_id and not is_valid_id(req_id):
            return jsonrpc_error(None, INVALID_REQUEST, "Invalid Request: 'id' must be a string, number, or null")

        if msg.get("jsonrpc") != "2.0":
            return jsonrpc_error(req_id if has_id else None, INVALID_REQUEST, "Invalid Request: 'jsonrpc' must be '2.0'")

        method = msg.get("method")
        if not isinstance(method, str) or not method:
            return jsonrpc_error(req_id if has_id else None, INVALID_REQUEST, "Invalid Request: 'method' must be a non-empty string")

        if "params" in msg and not isinstance(msg["params"], (dict, list)):
            return jsonrpc_error(req_id if has_id else None, INVALID_REQUEST, "Invalid Request: 'params' must be an object or array")

        params = msg.get("params")

        # Notifications have no "id" member and must never receive a response.
        if not has_id:
            if method == "notifications/initialized" and self.initialize_called:
                self.initialized = True
            return None

        return self._dispatch(req_id, method, params)

    def _dispatch(self, req_id: Any, method: str, params: Any) -> dict[str, Any]:
        if method == "ping":
            return jsonrpc_result(req_id, {})

        if method == "initialize":
            return self._handle_initialize(req_id, params)

        if method not in INITIALIZED_ONLY_METHODS:
            return jsonrpc_error(req_id, METHOD_NOT_FOUND, f"Method not found: {method}")

        if not self.initialized:
            return jsonrpc_error(req_id, SERVER_NOT_INITIALIZED, "Server not initialized")

        if method == "tools/list":
            return jsonrpc_result(req_id, {"tools": TOOLS})
        if method == "tools/call":
            return self._handle_tools_call(req_id, params)
        if method == "resources/list":
            return self._handle_resources_list(req_id)
        if method == "resources/read":
            return self._handle_resources_read(req_id, params)
        if method == "prompts/list":
            return jsonrpc_result(req_id, {"prompts": PROMPTS})
        if method == "prompts/get":
            return self._handle_prompts_get(req_id, params)

        return jsonrpc_error(req_id, METHOD_NOT_FOUND, f"Method not found: {method}")

    def _handle_initialize(self, req_id: Any, params: Any) -> dict[str, Any]:
        if self.initialize_called:
            return jsonrpc_error(req_id, INVALID_REQUEST, "Server already initialized")
        if params is not None and not isinstance(params, dict):
            return jsonrpc_error(req_id, INVALID_PARAMS, "'params' must be an object")

        requested = params.get("protocolVersion") if isinstance(params, dict) else None
        version = requested if requested in SUPPORTED_PROTOCOL_VERSIONS else DEFAULT_PROTOCOL_VERSION

        self.initialize_called = True
        return jsonrpc_result(
            req_id,
            {
                "protocolVersion": version,
                "capabilities": {
                    "tools": {},
                    "resources": {},
                    "prompts": {},
                },
                "serverInfo": SERVER_INFO,
            },
        )

    def _handle_tools_call(self, req_id: Any, params: Any) -> dict[str, Any]:
        if not isinstance(params, dict):
            return jsonrpc_error(req_id, INVALID_PARAMS, "'params' must be an object")
        name = params.get("name")
        if not isinstance(name, str) or not name:
            return jsonrpc_error(req_id, INVALID_PARAMS, "Missing or invalid tool 'name'")
        tool = TOOLS_BY_NAME.get(name)
        if tool is None:
            return jsonrpc_error(req_id, INVALID_PARAMS, f"Unknown tool: {name}")

        if "arguments" in params:
            arguments = params["arguments"]
        else:
            arguments = {}

        err = validate_against_schema(arguments, tool["inputSchema"])
        if err is not None:
            return jsonrpc_error(req_id, INVALID_PARAMS, err)

        if name == "echo":
            return jsonrpc_result(
                req_id,
                {
                    "content": [{"type": "text", "text": arguments["message"]}],
                    "isError": False,
                },
            )

        if name == "search_files":
            return self._tool_search_files(req_id, arguments)

        return jsonrpc_error(req_id, INVALID_PARAMS, f"Unknown tool: {name}")

    def _tool_search_files(self, req_id: Any, arguments: dict[str, Any]) -> dict[str, Any]:
        query = arguments["query"]
        subdir = arguments.get("subdir", "")

        if subdir:
            base_dir = self._safe_resolve(subdir)
            if base_dir is None:
                return jsonrpc_result(
                    req_id,
                    {
                        "content": [{"type": "text", "text": f"Error: path escapes shared root: {subdir}"}],
                        "isError": True,
                    },
                )
            if not os.path.isdir(base_dir):
                return jsonrpc_result(
                    req_id,
                    {
                        "content": [{"type": "text", "text": f"Error: subdirectory not found: {subdir}"}],
                        "isError": True,
                    },
                )
        else:
            base_dir = self.root

        if not os.path.isdir(base_dir):
            return jsonrpc_result(
                req_id,
                {
                    "content": [{"type": "text", "text": "Error: shared root folder does not exist"}],
                    "isError": True,
                },
            )

        needle = query.lower()
        matches: list[str] = []
        for rel, real in self._iter_safe_files(base_dir):
            try:
                with open(real, "r", encoding="utf-8") as fh:
                    for lineno, line in enumerate(fh, start=1):
                        if needle in line.lower():
                            matches.append(f"{rel}:{lineno}: {line.rstrip()}")
            except (OSError, UnicodeDecodeError):
                continue

        text = "\n".join(matches) if matches else f"No matches found for '{query}'."
        return jsonrpc_result(
            req_id,
            {
                "content": [{"type": "text", "text": text}],
                "isError": False,
            },
        )

    def _handle_resources_list(self, req_id: Any) -> dict[str, Any]:
        resources: list[dict[str, Any]] = []
        if os.path.isdir(self.root):
            for rel, real in self._iter_safe_files(self.root):
                resources.append(
                    {
                        "uri": f"file:///{quote(rel, safe='/')}",
                        "name": rel,
                        "mimeType": guess_mime(real),
                    }
                )
        return jsonrpc_result(req_id, {"resources": resources})

    def _handle_resources_read(self, req_id: Any, params: Any) -> dict[str, Any]:
        if not isinstance(params, dict):
            return jsonrpc_error(req_id, INVALID_PARAMS, "'params' must be an object")
        uri = params.get("uri")
        if not isinstance(uri, str) or not uri:
            return jsonrpc_error(req_id, INVALID_PARAMS, "Missing or invalid resource 'uri'")

        parsed = urlparse(uri)
        if parsed.scheme != "file" or parsed.netloc not in ("", "localhost"):
            return jsonrpc_error(req_id, INVALID_PARAMS, f"Unsupported resource URI: {uri}")

        decoded_path = unquote(parsed.path)
        if not decoded_path.startswith("/"):
            return jsonrpc_error(req_id, INVALID_PARAMS, f"Invalid file URI path: {uri}")
        rel = decoded_path.lstrip("/")
        if not rel:
            return jsonrpc_error(req_id, INVALID_PARAMS, f"Empty resource path: {uri}")

        real = self._safe_resolve(rel)
        if real is None:
            return jsonrpc_error(req_id, INVALID_PARAMS, f"Resource path escapes shared root: {uri}")
        if not os.path.isfile(real):
            return jsonrpc_error(req_id, RESOURCE_NOT_FOUND, f"Resource not found: {uri}")

        try:
            with open(real, "r", encoding="utf-8") as fh:
                text = fh.read()
        except (OSError, UnicodeDecodeError) as exc:
            return jsonrpc_error(req_id, INVALID_PARAMS, f"Could not read resource as UTF-8: {exc}")

        return jsonrpc_result(
            req_id,
            {
                "contents": [
                    {
                        "uri": uri,
                        "mimeType": guess_mime(real),
                        "text": text,
                    }
                ]
            },
        )

    def _handle_prompts_get(self, req_id: Any, params: Any) -> dict[str, Any]:
        if not isinstance(params, dict):
            return jsonrpc_error(req_id, INVALID_PARAMS, "'params' must be an object")
        name = params.get("name")
        if not isinstance(name, str) or not name:
            return jsonrpc_error(req_id, INVALID_PARAMS, "Missing or invalid prompt 'name'")
        prompt = PROMPTS_BY_NAME.get(name)
        if prompt is None:
            return jsonrpc_error(req_id, INVALID_PARAMS, f"Unknown prompt: {name}")

        raw_args = params.get("arguments", {})
        if not isinstance(raw_args, dict):
            return jsonrpc_error(req_id, INVALID_PARAMS, "'arguments' must be an object")

        for arg in prompt["arguments"]:
            arg_name = arg["name"]
            if arg.get("required") and arg_name not in raw_args:
                return jsonrpc_error(req_id, INVALID_PARAMS, f"Missing required argument: '{arg_name}'")
            if arg_name in raw_args:
                val = raw_args[arg_name]
                if not isinstance(val, str) or (arg.get("required") and not val):
                    return jsonrpc_error(req_id, INVALID_PARAMS, f"Argument '{arg_name}' must be a non-empty string")

        if name == "summarize_file":
            file_path = raw_args["path"]
            style = raw_args.get("style", "brief")
            text = f"Please provide a {style} summary of the file '{file_path}'."
        else:
            topic = raw_args["topic"]
            text = f"Please explain '{topic}' clearly with a concrete example."

        return jsonrpc_result(
            req_id,
            {
                "description": prompt["description"],
                "messages": [
                    {
                        "role": "user",
                        "content": {"type": "text", "text": text},
                    }
                ],
            },
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Build-Your-Own MCP server (stdio JSON-RPC 2.0)")
    parser.add_argument("--root", default=".", help="Shared folder exposed to tools and resources.")
    args = parser.parse_args()

    server = McpServer(args.root)
    print(f"MCP server ready (root={server.root})", file=sys.stderr, flush=True)

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        response = server.handle_line(line)
        if response is not None:
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
