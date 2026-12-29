"""Stdio JSON-RPC 2.0 / MCP client helpers used by the MCP server stage tests."""

from __future__ import annotations

import json
import queue
import subprocess
import threading
import time
from typing import Any

from harness import Program, fail, program_cmd


PARSE_ERROR = -32700
INVALID_REQUEST = -32600
METHOD_NOT_FOUND = -32601
INVALID_PARAMS = -32602
SERVER_NOT_INITIALIZED = -32002

CLIENT_INFO = {"name": "byo-mcp-tester", "version": "1.0.0"}
PROTOCOL_VERSION = "2025-03-26"


class McpClient(Program):
    """Manage ``python -m app.main`` over stdio with separate stdout/stderr streams.

    Subclasses ``harness.Program(stdin=True)`` so lifecycle helpers match every
    other course while keeping ``stderr`` out of the JSON-RPC ``stdout`` stream.
    """

    def __init__(self, *args: object, cwd=None, env: dict | None = None, timeout: float = 4.0):
        super().__init__(*args, cwd=cwd, env=env, stdin=True)
        self.timeout = timeout
        self._stdout_lines: queue.Queue[str | None] = queue.Queue()
        self._err = bytearray()
        self._raw_stdout = bytearray()

    def start(self) -> "McpClient":
        self.proc = subprocess.Popen(
            program_cmd(*self.args),
            cwd=self.cwd,
            env=self.env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        t_out = threading.Thread(target=self._pump_stdout, args=(self.proc.stdout,), daemon=True)
        t_err = threading.Thread(target=self._pump_stderr, args=(self.proc.stderr,), daemon=True)
        t_out.start()
        t_err.start()
        self._threads.extend([t_out, t_err])
        return self

    def _pump_stdout(self, stream) -> None:
        try:
            for raw_line in iter(stream.readline, b""):
                with self._lock:
                    self._raw_stdout.extend(raw_line)
                self._stdout_lines.put(raw_line.decode("utf-8", errors="replace"))
        finally:
            self._stdout_lines.put(None)

    def _pump_stderr(self, stream) -> None:
        for chunk in iter(lambda: stream.read1(4096) if hasattr(stream, "read1") else stream.read(1), b""):
            with self._lock:
                self._err.extend(chunk)

    def logs(self) -> str:
        with self._lock:
            out = bytes(self._raw_stdout).decode("utf-8", errors="replace")
            err = bytes(self._err).decode("utf-8", errors="replace")
        parts = []
        if out.strip():
            parts.append("[stdout]\n" + out)
        if err.strip():
            parts.append("[stderr]\n" + err)
        return "\n".join(parts)

    def send_raw(self, text: str) -> None:
        assert self.proc is not None and self.proc.stdin is not None
        if not self.alive:
            fail(
                f"Your server exited (code {self.proc.returncode}) before we could send:\n  {text!r}",
                self.logs(),
            )
        payload = text if text.endswith("\n") else text + "\n"
        try:
            self.proc.stdin.write(payload.encode("utf-8"))
            self.proc.stdin.flush()
        except BrokenPipeError:
            fail(
                f"Broken pipe while writing to your server's stdin:\n  {text!r}\n"
                "Did your server crash or exit early?",
                self.logs(),
            )

    def send_json(self, obj: Any) -> None:
        self.send_raw(json.dumps(obj))

    def recv_json(self, timeout: float | None = None) -> dict[str, Any]:
        wait = self.timeout if timeout is None else timeout
        try:
            line = self._stdout_lines.get(timeout=wait)
        except queue.Empty:
            fail(
                f"Timed out after {wait}s waiting for a JSON-RPC response line on stdout.\n"
                "Remember to terminate each response with '\\n' and call flush() (sys.stdout.flush()).",
                self.logs(),
            )
            raise
        if line is None:
            code = self.proc.poll() if self.proc else None
            fail(
                f"Your server closed stdout (exit code {code}) without sending a response.",
                self.logs(),
            )
        stripped = line.strip()
        if not stripped:
            fail(
                "Received a blank line on stdout instead of a JSON-RPC response object.",
                self.logs(),
            )
        try:
            data = json.loads(stripped)
        except json.JSONDecodeError as exc:
            fail(
                f"Received a non-JSON line on stdout ({exc.msg}): {stripped!r}\n"
                "In MCP stdio mode, stdout is strictly for JSON-RPC messages — send debug logs to sys.stderr.",
                self.logs(),
            )
            raise
        if not isinstance(data, dict):
            fail(f"Expected a JSON object response, got {type(data).__name__}: {data!r}", self.logs())
        return data

    def request(self, req_id: Any, method: str, params: Any = None, *, include_params: bool = False) -> dict[str, Any]:
        msg: dict[str, Any] = {"jsonrpc": "2.0", "id": req_id, "method": method}
        if params is not None or include_params:
            msg["params"] = params
        self.send_json(msg)
        return self.recv_json()

    def notify(self, method: str, params: Any = None) -> None:
        msg: dict[str, Any] = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        self.send_json(msg)

    def assert_no_response(self, sentinel_id: str = "__sentinel_ping__") -> None:
        """Send a ping right after a notification and verify the ping is the very next line."""
        resp = self.request(sentinel_id, "ping")
        if resp.get("id") != sentinel_id or "result" not in resp:
            fail(
                f"Expected no response to the notification (so our follow-up ping id={sentinel_id!r} "
                f"should arrive next), but received:\n  {resp!r}",
                self.logs(),
            )

    def initialize(self, req_id: int = 1, protocol_version: str = PROTOCOL_VERSION) -> dict[str, Any]:
        resp = self.request(
            req_id,
            "initialize",
            {
                "protocolVersion": protocol_version,
                "capabilities": {},
                "clientInfo": CLIENT_INFO,
            },
        )
        expect_result(resp, req_id, logs=self.logs)
        self.notify("notifications/initialized")
        return resp["result"]

    def close_stdin(self) -> None:
        if self.proc and self.proc.stdin and not self.proc.stdin.closed:
            self.proc.stdin.close()

    def stop(self) -> None:
        self.close_stdin()
        if self.proc and self.proc.poll() is None:
            deadline = time.time() + 1.0
            while time.time() < deadline and self.proc.poll() is None:
                time.sleep(0.05)
        super().stop()


def expect_result(resp: dict[str, Any], expected_id: Any, logs=None) -> dict[str, Any]:
    msg_logs = logs() if callable(logs) else logs
    if resp.get("jsonrpc") != "2.0":
        fail(f"Expected 'jsonrpc': '2.0', got {resp!r}", msg_logs)
    if resp.get("id") != expected_id or type(resp.get("id")) is not type(expected_id):
        fail(f"Expected response 'id' to be {expected_id!r}, got {resp.get('id')!r} in {resp!r}", msg_logs)
    if "error" in resp:
        fail(f"Expected a 'result' response, but got an error: {resp!r}", msg_logs)
    if "result" not in resp or not isinstance(resp["result"], dict):
        fail(f"Expected 'result' to be a JSON object in {resp!r}", msg_logs)
    return resp["result"]


def expect_error(resp: dict[str, Any], expected_id: Any, expected_code: int, logs=None) -> dict[str, Any]:
    msg_logs = logs() if callable(logs) else logs
    if resp.get("jsonrpc") != "2.0":
        fail(f"Expected 'jsonrpc': '2.0', got {resp!r}", msg_logs)
    if resp.get("id") != expected_id or type(resp.get("id")) is not type(expected_id):
        fail(f"Expected error 'id' to be {expected_id!r}, got {resp.get('id')!r} in {resp!r}", msg_logs)
    if "result" in resp:
        fail(f"Expected an 'error' response with code {expected_code}, but got a result: {resp!r}", msg_logs)
    err = resp.get("error")
    if not isinstance(err, dict):
        fail(f"Expected 'error' to be a JSON object in {resp!r}", msg_logs)
    if err.get("code") != expected_code:
        fail(f"Expected error code {expected_code}, got {err.get('code')!r} in {resp!r}", msg_logs)
    if not isinstance(err.get("message"), str) or not err["message"].strip():
        fail(f"Expected error 'message' to be a non-empty string in {resp!r}", msg_logs)
    return err
