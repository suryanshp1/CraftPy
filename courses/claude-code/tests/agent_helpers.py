"""Offline test helpers: scripted OpenAI-compatible mock LLM HTTP server."""

from __future__ import annotations

import json
import shlex
import sys
import threading
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable, Iterator, Optional

from harness import Result, fail, run_program

TESTS_DIR = Path(__file__).resolve().parent
MOCK_LSP_PATH = TESTS_DIR / "mock_lsp.py"


def lsp_cmd() -> str:
    """Command string to launch the bundled offline Python AST LSP server."""
    return f"{shlex.quote(sys.executable)} -u {shlex.quote(str(MOCK_LSP_PATH))}"


def assistant_text(content: str) -> dict[str, Any]:
    return {
        "id": "chatcmpl-mock",
        "object": "chat.completion",
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": content},
                "finish_reason": "stop",
            }
        ],
    }


def assistant_tool_calls(*calls: tuple[str, str, dict[str, Any]]) -> dict[str, Any]:
    """Build a Chat Completions response requesting one or more tool calls.

    Each tuple is ``(call_id, tool_name, arguments_dict)``.
    """
    return {
        "id": "chatcmpl-mock",
        "object": "chat.completion",
        "choices": [
            {
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": None,
                    "tool_calls": [
                        {
                            "id": call_id,
                            "type": "function",
                            "function": {
                                "name": name,
                                "arguments": json.dumps(args),
                            },
                        }
                        for call_id, name, args in calls
                    ],
                },
                "finish_reason": "tool_calls",
            }
        ],
    }


class MockLLM:
    """Local OpenAI-compatible `/chat/completions` mock server."""

    def __init__(self, handler: Callable[[dict[str, Any], int, dict[str, str]], dict[str, Any]]):
        self._handler = handler
        self.requests: list[dict[str, Any]] = []
        self.headers: list[dict[str, str]] = []
        self.paths: list[str] = []
        self.errors: list[str] = []
        self._lock = threading.Lock()
        self._httpd: Optional[ThreadingHTTPServer] = None
        self._thread: Optional[threading.Thread] = None

    @property
    def base_url(self) -> str:
        assert self._httpd is not None
        host, port = self._httpd.server_address
        return f"http://{host}:{port}/v1"

    def start(self) -> "MockLLM":
        mock = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self) -> None:  # noqa: N802
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length) if length else b"{}"
                try:
                    payload = json.loads(raw.decode("utf-8"))
                except Exception as exc:
                    mock.errors.append(f"Invalid JSON request body: {exc}")
                    self.send_response(400)
                    self.end_headers()
                    self.wfile.write(json.dumps({"error": str(exc)}).encode("utf-8"))
                    return

                hdrs = {k.lower(): v for k, v in self.headers.items()}
                with mock._lock:
                    turn = len(mock.requests)
                    mock.requests.append(payload)
                    mock.headers.append(hdrs)
                    mock.paths.append(self.path)

                try:
                    resp = mock._handler(payload, turn, hdrs)
                except Exception as exc:
                    mock.errors.append(f"Mock handler error on turn {turn}: {exc}")
                    self.send_response(500)
                    self.end_headers()
                    self.wfile.write(json.dumps({"error": str(exc)}).encode("utf-8"))
                    return

                body = json.dumps(resp).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
                return

        self._httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._thread = threading.Thread(target=self._httpd.serve_forever, daemon=True)
        self._thread.start()
        return self

    def stop(self) -> None:
        if self._httpd is not None:
            self._httpd.shutdown()
            self._httpd.server_close()
            self._httpd = None
        if self._thread is not None:
            self._thread.join(timeout=2)
            self._thread = None


@contextmanager
def mock_llm(
    responses_or_fn: list[dict[str, Any]] | Callable[[dict[str, Any], int, dict[str, str]], dict[str, Any]],
) -> Iterator[MockLLM]:
    """Start a MockLLM serving either a scripted list of responses or a dynamic callback."""
    if isinstance(responses_or_fn, list):
        script = list(responses_or_fn)

        def _handler(_payload: dict[str, Any], turn: int, _headers: dict[str, str]) -> dict[str, Any]:
            if turn >= len(script):
                raise RuntimeError(f"Unexpected extra LLM request #{turn + 1} (script has {len(script)})")
            return script[turn]

        server = MockLLM(_handler)
    else:
        server = MockLLM(responses_or_fn)

    server.start()
    try:
        yield server
    finally:
        server.stop()


def run_agent(
    prompt: str,
    llm: MockLLM,
    *extra_args: object,
    cwd: Path | str | None = None,
    api_key: str = "test-api-key",
    model: str = "anthropic/claude-haiku-4.5",
    timeout: float = 15,
) -> Result:
    env = {
        "OPENAI_BASE_URL": llm.base_url,
        "OPENAI_API_KEY": api_key,
        "MODEL": model,
    }
    res = run_program("-p", prompt, *extra_args, cwd=cwd, env=env, timeout=timeout)
    if res.returncode != 0:
        fail(f"Agent exited with code {res.returncode}.", res.logs)
    if llm.errors:
        fail("Mock LLM encountered errors:\n" + "\n".join(llm.errors), res.logs)
    return res


def tool_names(payload: dict[str, Any]) -> list[str]:
    names = []
    for tool in payload.get("tools") or []:
        if isinstance(tool, dict):
            fn = tool.get("function") or {}
            if fn.get("name"):
                names.append(fn["name"])
    return names


def find_tool(payload: dict[str, Any], name: str) -> Optional[dict[str, Any]]:
    for tool in payload.get("tools") or []:
        if isinstance(tool, dict):
            fn = tool.get("function") or {}
            if fn.get("name") == name:
                return fn
    return None


def tool_messages(payload: dict[str, Any]) -> list[dict[str, Any]]:
    return [m for m in payload.get("messages") or [] if m.get("role") == "tool"]


def all_message_text(payload: dict[str, Any]) -> str:
    parts = []
    for m in payload.get("messages") or []:
        content = m.get("content")
        if isinstance(content, str):
            parts.append(content)
    return "\n".join(parts)


def write_skill(
    skills_dir: Path,
    folder: str,
    *,
    name: Optional[str] = None,
    description: str = "",
    body: str = "",
    context: Optional[str] = None,
    scripts: Optional[dict[str, str]] = None,
) -> Path:
    skill_dir = skills_dir / folder
    skill_dir.mkdir(parents=True, exist_ok=True)
    fm_lines = ["---"]
    if name is not None:
        fm_lines.append(f"name: {name}")
    if description:
        fm_lines.append(f"description: {description}")
    if context:
        fm_lines.append(f"context: {context}")
    fm_lines.append("---")
    (skill_dir / "SKILL.md").write_text("\n".join(fm_lines) + "\n\n" + body + "\n", encoding="utf-8")
    if scripts:
        scripts_dir = skill_dir / "scripts"
        scripts_dir.mkdir(parents=True, exist_ok=True)
        for rel, content in scripts.items():
            p = scripts_dir / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding="utf-8")
            p.chmod(0o755)
    return skill_dir
