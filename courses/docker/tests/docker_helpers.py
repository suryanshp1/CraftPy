"""Helpers for the Build your own Docker stage tests (100% offline, stdlib only)."""

from __future__ import annotations

import hashlib
import http.server
import io
import json
import tarfile
import threading
import urllib.parse
from contextlib import contextmanager
from typing import Iterator

IMAGE = "local/test"


def build_tar_gz(entries: list[dict]) -> tuple[bytes, str]:
    """Build an in-memory gzipped tar archive and return ``(bytes, 'sha256:<hex>')``.

    Each entry dict supports:
      - ``name``: archive member path (str)
      - ``data``: file bytes (optional, for regular files)
      - ``mode``: permission bits (default 0o644)
      - ``type``: ``'file'`` (default), ``'dir'``, or ``'symlink'``
      - ``linkname``: target path for symlinks
    """
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        for entry in entries:
            kind = entry.get("type", "file")
            info = tarfile.TarInfo(name=entry["name"])
            if kind == "dir":
                info.type = tarfile.DIRTYPE
                info.mode = entry.get("mode", 0o755)
                tar.addfile(info)
            elif kind == "symlink":
                info.type = tarfile.SYMTYPE
                info.linkname = entry["linkname"]
                info.mode = entry.get("mode", 0o777)
                tar.addfile(info)
            else:
                data = entry.get("data", b"")
                info.type = tarfile.REGTYPE
                info.size = len(data)
                info.mode = entry.get("mode", 0o644)
                tar.addfile(info, io.BytesIO(data))
    blob = buf.getvalue()
    digest = "sha256:" + hashlib.sha256(blob).hexdigest()
    return blob, digest


def build_manifest(layers: list[tuple[bytes, str]]) -> dict:
    """Build a minimal Docker Registry v2 schema 2 manifest."""
    return {
        "schemaVersion": 2,
        "mediaType": "application/vnd.docker.distribution.manifest.v2+json",
        "config": {
            "mediaType": "application/vnd.docker.container.image.v1+json",
            "digest": "sha256:" + "0" * 64,
            "size": 2,
        },
        "layers": [
            {
                "mediaType": "application/vnd.docker.image.rootfs.diff.tar.gzip",
                "digest": digest,
                "size": len(blob),
            }
            for blob, digest in layers
        ],
    }


@contextmanager
def mock_registry(
    images: dict[tuple[str, str], dict],
    blobs: dict[str, bytes],
    *,
    require_bearer: bool = False,
    token_value: str = "test-offline-token-123",
    service: str = "local-registry",
) -> Iterator[tuple[str, list[dict]]]:
    """Start a local offline Docker Registry HTTP API V2 server.

    Yields ``(base_url, request_log)``.
    """
    requests_log: list[dict] = []

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, format, *args):  # noqa: A002
            return

        def _send_json(self, status: int, payload: dict, extra_headers: dict | None = None):
            body = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            for k, v in (extra_headers or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def _check_auth(self, scope: str) -> bool:
            if not require_bearer:
                return True
            auth = self.headers.get("Authorization", "")
            if auth == f"Bearer {token_value}":
                return True
            base = f"http://127.0.0.1:{self.server.server_port}"
            challenge = f'Bearer realm="{base}/token",service="{service}",scope="{scope}"'
            self._send_json(
                401,
                {"errors": [{"code": "UNAUTHORIZED", "message": "authentication required"}]},
                {"WWW-Authenticate": challenge},
            )
            return False

        def do_GET(self):  # noqa: N802
            parsed = urllib.parse.urlsplit(self.path)
            requests_log.append(
                {
                    "method": "GET",
                    "path": parsed.path,
                    "query": parsed.query,
                    "auth": self.headers.get("Authorization", ""),
                }
            )

            if parsed.path == "/v2/":
                self._send_json(200, {})
                return

            if parsed.path == "/token":
                qs = dict(urllib.parse.parse_qsl(parsed.query))
                self._send_json(
                    200,
                    {"token": token_value, "service": qs.get("service", ""), "scope": qs.get("scope", "")},
                )
                return

            if parsed.path.startswith("/v2/") and "/manifests/" in parsed.path:
                rest = parsed.path[len("/v2/") :]
                repo, tag = rest.split("/manifests/", 1)
                if not self._check_auth(f"repository:{repo}:pull"):
                    return
                manifest = images.get((repo, tag))
                if manifest is None:
                    self._send_json(404, {"errors": [{"code": "MANIFEST_UNKNOWN"}]})
                    return
                self._send_json(
                    200,
                    manifest,
                    {"Content-Type": "application/vnd.docker.distribution.manifest.v2+json"},
                )
                return

            if parsed.path.startswith("/v2/") and "/blobs/" in parsed.path:
                rest = parsed.path[len("/v2/") :]
                repo, digest = rest.split("/blobs/", 1)
                if not self._check_auth(f"repository:{repo}:pull"):
                    return
                blob = blobs.get(digest)
                if blob is None:
                    self._send_json(404, {"errors": [{"code": "BLOB_UNKNOWN"}]})
                    return
                self.send_response(200)
                self.send_header("Content-Type", "application/octet-stream")
                self.send_header("Content-Length", str(len(blob)))
                self.end_headers()
                self.wfile.write(blob)
                return

            self._send_json(404, {"errors": [{"code": "NOT_FOUND"}]})

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_port
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{port}", requests_log
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
