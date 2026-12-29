"""Stage 6 — Fetch an image from a local offline Docker Registry v2 HTTP server."""
import hashlib
import os
import sys
import tempfile
from pathlib import Path

from docker_helpers import build_manifest, build_tar_gz, mock_registry
from harness import check, expect_eq, run_program


def test_pull_and_run_unauthenticated_image():
    layer_blob, layer_digest = build_tar_gz(
        [
            {"name": "etc", "type": "dir"},
            {"name": "etc/app.txt", "data": b"pulled-from-local-registry\n"},
            {"name": "bin", "type": "dir"},
            {
                "name": "bin/hello.sh",
                "data": b"#!/bin/sh\ncat etc/app.txt\n",
                "mode": 0o755,
            },
        ]
    )
    manifest = build_manifest([(layer_blob, layer_digest)])
    images = {("demo/app", "latest"): manifest}
    blobs = {layer_digest: layer_blob}

    with mock_registry(images, blobs) as (base_url, log):
        image_ref = f"{base_url}/demo/app:latest"
        if os.name == "posix":
            res = run_program("run", image_ref, "bin/hello.sh", timeout=15)
            expect_eq(res.returncode, 0, "exit code running script from pulled image", res.logs)
            expect_eq(res.stdout, "pulled-from-local-registry\n", "output of bin/hello.sh", res.logs)
        else:
            probe = "from pathlib import Path; print(Path('etc/app.txt').read_text(encoding='utf-8'), end='')"
            res = run_program("run", image_ref, sys.executable, "-c", probe, timeout=15)
            expect_eq(res.returncode, 0, "exit code reading file from pulled image", res.logs)
            expect_eq(res.stdout, "pulled-from-local-registry\n", "contents of etc/app.txt", res.logs)

        paths = [entry["path"] for entry in log]
        check(
            "/v2/demo/app/manifests/latest" in paths,
            f"Expected GET /v2/demo/app/manifests/latest, saw requests: {paths}",
            res.logs,
        )
        check(
            f"/v2/demo/app/blobs/{layer_digest}" in paths,
            f"Expected GET /v2/demo/app/blobs/{layer_digest}, saw requests: {paths}",
            res.logs,
        )


def test_bearer_auth_and_multi_layer_ordering():
    layer1_blob, layer1_digest = build_tar_gz(
        [
            {"name": "version.txt", "data": b"v1\n"},
            {"name": "base.txt", "data": b"from-layer-1\n"},
        ]
    )
    layer2_blob, layer2_digest = build_tar_gz(
        [
            {"name": "version.txt", "data": b"v2\n"},
            {"name": "top.txt", "data": b"from-layer-2\n"},
        ]
    )
    manifest = build_manifest([(layer1_blob, layer1_digest), (layer2_blob, layer2_digest)])
    images = {("org/secure", "v2"): manifest}
    blobs = {layer1_digest: layer1_blob, layer2_digest: layer2_blob}

    with mock_registry(images, blobs, require_bearer=True, token_value="offline-jwt-demo") as (base_url, log):
        probe = (
            "from pathlib import Path; "
            "print(Path('version.txt').read_text(encoding='utf-8').strip(), "
            "Path('base.txt').read_text(encoding='utf-8').strip(), "
            "Path('top.txt').read_text(encoding='utf-8').strip(), sep='|')"
        )
        res = run_program("run", f"{base_url}/org/secure:v2", sys.executable, "-c", probe, timeout=15)
        expect_eq(res.returncode, 0, "exit code pulling bearer-protected multi-layer image", res.logs)
        expect_eq(res.stdout.strip(), "v2|from-layer-1|from-layer-2", "layered file contents", res.logs)

        token_hits = [e for e in log if e["path"] == "/token"]
        check(bool(token_hits), "Expected client to fetch a Bearer token from /token on 401.", res.logs)
        authed_blobs = [e for e in log if e["path"].startswith("/v2/org/secure/blobs/") and e["auth"] == "Bearer offline-jwt-demo"]
        expect_eq(len(authed_blobs), 2, "authenticated blob downloads", res.logs)


def test_rejects_tar_path_traversal_and_unsafe_symlink():
    with tempfile.TemporaryDirectory() as tmp:
        outside_file = Path(tmp) / "pwned.txt"

        # Case 1: relative traversal `../../pwned.txt`
        evil_blob, evil_digest = build_tar_gz(
            [{"name": "../../pwned.txt", "data": b"escaped"}]
        )
        manifest = build_manifest([(evil_blob, evil_digest)])
        with mock_registry({("evil/slip", "latest"): manifest}, {evil_digest: evil_blob}) as (base_url, _):
            res = run_program("run", f"{base_url}/evil/slip:latest", sys.executable, "-c", "print('should fail')", timeout=15)
            check(res.returncode != 0, "Expected non-zero exit code when a layer contains '../' path traversal.", res.logs)
            check(not outside_file.exists(), "Path traversal wrote outside the container rootfs!", res.logs)

        # Case 2: absolute path inside tar
        abs_target = str(outside_file)
        abs_blob, abs_digest = build_tar_gz(
            [{"name": abs_target, "data": b"escaped"}]
        )
        abs_manifest = build_manifest([(abs_blob, abs_digest)])
        with mock_registry({("evil/abs", "latest"): abs_manifest}, {abs_digest: abs_blob}) as (base_url, _):
            res = run_program("run", f"{base_url}/evil/abs:latest", sys.executable, "-c", "print('should fail')", timeout=15)
            check(res.returncode != 0, "Expected non-zero exit code when a layer contains an absolute path.", res.logs)
            check(not outside_file.exists(), "Absolute path layer entry wrote outside the container rootfs!", res.logs)

        # Case 3: escaping symlink
        sym_blob, sym_digest = build_tar_gz(
            [{"name": "badlink", "type": "symlink", "linkname": "../../etc/passwd"}]
        )
        sym_manifest = build_manifest([(sym_blob, sym_digest)])
        with mock_registry({("evil/sym", "latest"): sym_manifest}, {sym_digest: sym_blob}) as (base_url, _):
            res = run_program("run", f"{base_url}/evil/sym:latest", sys.executable, "-c", "print('should fail')", timeout=15)
            check(res.returncode != 0, "Expected non-zero exit code when a layer contains an escaping symlink.", res.logs)


def test_rejects_tampered_layer_digest():
    real_blob, _real_digest = build_tar_gz([{"name": "ok.txt", "data": b"tampered"}])
    wrong_digest = "sha256:" + hashlib.sha256(b"different-bytes").hexdigest()
    manifest = build_manifest([(real_blob, wrong_digest)])
    with mock_registry({("demo/bad-digest", "latest"): manifest}, {wrong_digest: real_blob}) as (base_url, _):
        res = run_program("run", f"{base_url}/demo/bad-digest:latest", sys.executable, "-c", "print('should fail')", timeout=15)
        check(res.returncode != 0, "Expected non-zero exit code when blob SHA-256 does not match manifest digest.", res.logs)
