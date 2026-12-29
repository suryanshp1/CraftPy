"""Shared HTTP & mock-upstream helpers for Build your own Firewall tests."""

from __future__ import annotations

import http.client
import json
import threading
from contextlib import contextmanager
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable, Iterator

from harness import fail, free_port, server


@dataclass
class RecordedRequest:
    method: str
    path: str
    headers: dict[str, str]  # lower-cased keys
    raw_headers: list[tuple[str, str]]
    body: bytes


@dataclass
class UpstreamResponse:
    status: int = 200
    body: bytes = b'{"ok": true}'
    headers: dict[str, str] = field(default_factory=lambda: {"Content-Type": "application/json"})


class MockUpstream:
    """In-process mock HTTP origin server running on an ephemeral free port."""

    def __init__(self, handler_fn: Callable[[RecordedRequest], UpstreamResponse] | None = None):
        self.port = free_port()
        self.url = f"http://127.0.0.1:{self.port}"
        self.requests: list[RecordedRequest] = []
        self._lock = threading.Lock()
        self._handler_fn = handler_fn or self._default_handler
        self._httpd: ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None

    @staticmethod
    def _default_handler(req: RecordedRequest) -> UpstreamResponse:
        payload = {
            "method": req.method,
            "path": req.path,
            "headers": req.headers,
            "body": req.body.decode("utf-8", errors="replace"),
        }
        return UpstreamResponse(
            status=200,
            body=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )

    def start(self) -> "MockUpstream":
        parent = self

        class _Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, format: str, *args: Any) -> None:
                pass

            def _serve(self) -> None:
                length = int(self.headers.get("Content-Length", "0") or "0")
                body = self.rfile.read(length) if length > 0 else b""
                raw_hdrs = list(self.headers.items())
                hdrs = {k.lower(): v for k, v in raw_hdrs}
                rec = RecordedRequest(
                    method=self.command,
                    path=self.path,
                    headers=hdrs,
                    raw_headers=raw_hdrs,
                    body=body,
                )
                with parent._lock:
                    parent.requests.append(rec)
                resp = parent._handler_fn(rec)
                self.send_response(resp.status)
                has_ct = any(k.lower() == "content-type" for k in resp.headers)
                has_cl = any(k.lower() == "content-length" for k in resp.headers)
                for k, v in resp.headers.items():
                    self.send_header(k, v)
                if not has_ct:
                    self.send_header("Content-Type", "text/plain")
                if not has_cl:
                    self.send_header("Content-Length", str(len(resp.body)))
                self.send_header("Connection", "close")
                self.end_headers()
                if self.command != "HEAD" and resp.body:
                    self.wfile.write(resp.body)

            do_GET = _serve
            do_POST = _serve
            do_PUT = _serve
            do_PATCH = _serve
            do_DELETE = _serve
            do_HEAD = _serve
            do_OPTIONS = _serve

        self._httpd = ThreadingHTTPServer(("127.0.0.1", self.port), _Handler)
        self._httpd.daemon_threads = True
        self._thread = threading.Thread(target=self._httpd.serve_forever, daemon=True)
        self._thread.start()
        return self

    def stop(self) -> None:
        if self._httpd is not None:
            self._httpd.shutdown()
            self._httpd.server_close()
        if self._thread is not None:
            self._thread.join(timeout=2)

    @property
    def request_count(self) -> int:
        with self._lock:
            return len(self.requests)

    def last_request(self) -> RecordedRequest | None:
        with self._lock:
            return self.requests[-1] if self.requests else None

    def __enter__(self) -> "MockUpstream":
        return self.start()

    def __exit__(self, *exc: Any) -> None:
        self.stop()


@contextmanager
def firewall(
    upstream_url: str,
    rules_path: Path | str | None = None,
    log_path: Path | str | None = None,
    threshold: int | None = None,
    mode: str | None = None,
) -> Iterator[tuple[int, Any]]:
    """Start the learner's firewall on a free port and yield (port, program)."""
    port = free_port()
    args: list[object] = ["--listen", port, "--upstream", upstream_url]
    if rules_path is not None:
        args.extend(["--rules", str(rules_path)])
    if log_path is not None:
        args.extend(["--log", str(log_path)])
    if threshold is not None:
        args.extend(["--threshold", threshold])
    if mode is not None:
        args.extend(["--mode", mode])
    with server(*args, port=port, timeout=6) as prog:
        yield port, prog


def http_request(
    port: int,
    method: str,
    path: str,
    headers: dict[str, str] | None = None,
    body: bytes | str | None = None,
    timeout: float = 5.0,
    logs=None,
) -> tuple[int, dict[str, str], bytes]:
    """Send an HTTP/1.1 request to 127.0.0.1:port without following redirects."""
    if isinstance(body, str):
        body = body.encode("utf-8")
    req_headers = dict(headers or {})
    if body is not None and not any(k.lower() == "content-length" for k in req_headers):
        req_headers["Content-Length"] = str(len(body))
    req_headers.setdefault("Connection", "close")
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=timeout)
    try:
        conn.request(method, path, body=body, headers=req_headers)
        resp = conn.getresponse()
        resp_body = resp.read()
        resp_headers = {k.lower(): v for k, v in resp.getheaders()}
        return resp.status, resp_headers, resp_body
    except Exception as exc:  # noqa: BLE001
        fail(
            f"HTTP {method} {path} to firewall port {port} failed: {exc}",
            logs() if callable(logs) else logs,
        )
        raise
    finally:
        conn.close()


def parse_json_body(body: bytes, logs=None) -> dict[str, Any]:
    try:
        data = json.loads(body.decode("utf-8"))
    except Exception as exc:  # noqa: BLE001
        fail(
            f"Expected a valid JSON response body, got {body!r} ({exc})",
            logs() if callable(logs) else logs,
        )
        raise
    if not isinstance(data, dict):
        fail(f"Expected JSON object, got {data!r}", logs() if callable(logs) else logs)
    return data


def write_rules(path: Path, data: dict[str, Any]) -> Path:
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return path


def read_audit_log(path: Path, logs=None) -> list[dict[str, Any]]:
    if not path.exists():
        fail(
            f"Audit log file {path} was not created. Did you write JSONL entries when --log is passed?",
            logs() if callable(logs) else logs,
        )
    raw = path.read_text(encoding="utf-8").strip()
    if not raw:
        fail(
            f"Audit log file {path} is empty.",
            logs() if callable(logs) else logs,
        )
    entries: list[dict[str, Any]] = []
    for idx, line in enumerate(raw.splitlines(), start=1):
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as exc:
            fail(
                f"Audit log line {idx} is not valid JSON: {line!r} ({exc})",
                logs() if callable(logs) else logs,
            )
            raise
        if not isinstance(obj, dict):
            fail(f"Audit log line {idx} must be a JSON object, got {obj!r}", logs() if callable(logs) else logs)
        entries.append(obj)
    return entries
