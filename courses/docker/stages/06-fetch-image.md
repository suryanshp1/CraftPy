---
order: 6
id: fetch-image
title: Fetch an image from the Docker Registry
difficulty: hard
extension: base
estimate: 50
concepts:
  - Docker Registry HTTP API V2
  - OCI manifest
  - Bearer auth
  - SHA-256 verification
  - tarfile
  - Zip Slip
test: test_06_fetch_image.py
hints:
  - Parse `http://127.0.0.1:<port>/<repo>:<tag>` with `urllib.parse.urlsplit`. Only split `:tag`
    after the last `/` so a port number like `:5000` is never mistaken for a tag!
  - "On HTTP `401`, parse `realm`, `service`, and `scope` from `WWW-Authenticate: Bearer ...` with
    `re.findall(r'(\\w+)=\"([^\"]*)\"', header)`, fetch JSON from `realm?service=...&scope=...`, and
    retry with `Authorization: Bearer <token>`."
  - Verify every downloaded layer's `hashlib.sha256(blob).hexdigest()` against the manifest's
    `digest` (`sha256:<hex>`) before extracting it.
  - Before extracting each tar member, reject absolute paths, `..` components, special device/FIFO
    entries, and symlinks/hardlinks whose resolved target leaves `os.path.realpath(rootfs)`.
ref_files:
  - app/main.py
check:
  question: Why does Docker Registry V2 address image layers by SHA-256 digest (`sha256:...`)?
  options:
    - To hide layer filenames from browsers
    - Content addressing lets registries deduplicate identical layers and lets clients verify
      integrity on download
    - HTTP/1.1 forbids downloading tarballs by name
  answer: 1
  explanation: Content-addressed layers are safely cacheable, immutable, shareable across images, and
    tamper-evident.
---

Container images aren't magic binaries — they are a JSON **manifest** pointing to one or more
content-addressed **gzipped tar archives** (layers) served over plain HTTP.

In this final stage, you will implement a real **Docker Registry HTTP API V2** client using
only Python's standard library (`urllib`, `json`, `hashlib`, `tarfile`, `io`). The tests spin
up a local mock registry on `127.0.0.1`, so everything runs **100% offline**.

## Your task

When `<image>` is a registry reference such as `http://127.0.0.1:5000/demo/app:latest` (or
`127.0.0.1:5000/org/secure:v2`, defaulting tag to `latest` if omitted):

1. **Fetch the manifest:**
   `GET {base_url}/v2/{repo}/manifests/{tag}`
   with header:
   `Accept: application/vnd.docker.distribution.manifest.v2+json, application/vnd.oci.image.manifest.v1+json`
2. **Handle optional Bearer token authentication:**
   If the registry returns **HTTP 401** with a `WWW-Authenticate: Bearer realm="...",service="...",scope="..."`
   challenge:
   - Fetch `GET {realm}?service={service}&scope={scope}`.
   - Read `"token"` (or `"access_token"`) from the JSON response.
   - Retry the manifest request and send `Authorization: Bearer <token>` on every blob download.
3. **Download & verify every layer in order:**
   For each entry in `manifest["layers"]`:
   - Download `GET {base_url}/v2/{repo}/blobs/{digest}`.
   - Compute its SHA-256 digest and verify it matches `digest` (`sha256:<hex>`). Abort with a
     non-zero exit code on mismatch.
4. **Safely extract each `.tar.gz` layer into the temp `rootfs`:**
   - Extract layers **in manifest order** so later layers cleanly overwrite files from earlier ones.
   - Preserve regular-file permission bits (like `0o755` for `bin/hello.sh`) without setuid/setgid.
   - **Block Tar Slip / Zip Slip attacks** — abort with a non-zero exit code if any member has:
     - an absolute path (e.g. `/tmp/pwned.txt`),
     - any `..` path traversal segment (e.g. `../../pwned.txt`),
     - a symlink or hardlink that is absolute or resolves outside `rootfs`,
     - a device node or FIFO.
5. **Run the command inside the extracted `rootfs`**, using the filesystem and process isolation
   you built in Stages 4 and 5, and clean up the temporary `rootfs` when it exits.

## What you need to know

### The Registry HTTP API V2 flow

```text
Client                                 Registry / Auth Server
  |-- GET /v2/org/secure/manifests/v2 ------->|
  |<-- 401 WWW-Authenticate: Bearer ... ------|  (skipped if public)
  |-- GET /token?service=...&scope=... ------>|
  |<-- 200 {"token": "..."} ------------------|
  |-- GET /v2/org/secure/manifests/v2 ------->|  (Authorization: Bearer ...)
  |<-- 200 {"layers": [{"digest": ...}]} -----|
  |-- GET /v2/org/secure/blobs/sha256:... --->|  (Authorization: Bearer ...)
  |<-- 200 <gzipped tar bytes> ---------------|
```

### Why manual tar extraction checks matter

A naive `tar.extractall(rootfs)` trusts every filename and symlink inside a downloaded archive.
If a registry is compromised (or serves a malicious image), an archive containing
`../../.bashrc` or a symlink pointing to `/etc/passwd` can overwrite host files outside your
temporary directory. Checking both lexical path parts **and** `os.path.realpath()` containment
with `os.path.commonpath()` prevents every classic Tar Slip variant across Python versions.

## Step by step

1. Write `parse_registry_ref(image)` to extract `(base_url, repo, tag)` without confusing a
   `host:port` colon with a `:tag` colon.
2. Write `_http_get`, `_parse_bearer_challenge`, and `_fetch_bearer_token` with `urllib.request`.
3. Write `_verify_sha256(data, digest)` using `hashlib.sha256`.
4. Write `safe_extract_tar_gz(blob, rootfs)` using `tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz")`.
5. Remove existing file/symlink/dir at `dest` before overwriting so multi-layer updates work cleanly.
6. Apply `os.chmod(dest, member.mode & 0o777)` on extracted regular files so executables keep `+x`.
7. Wire `pull_image_into_rootfs` into `main()` inside your `TemporaryDirectory` block, before
   executing the command.

## Run the tests

```bash
python tester.py --all
```

Every stage from 1 through 6 should pass!

## Common mistakes

- **Splitting `image.split(":")` naively** — breaks URLs with ports like `http://127.0.0.1:5000/repo:v2`.
- **Forgetting `Authorization: Bearer <token>` on blob downloads** — sending it only on the
  manifest request causes 401 on `/blobs/...`.
- **Extracting layers with `tar.extractall()` directly** — vulnerable to `../../escape` and
  escaping symlinks.
- **Not overwriting existing symlinks/files between layers** — layer 2 updating a file from
  layer 1 can fail or follow a stale symlink.
- **Dropping executable bits** — `bin/hello.sh` fails with `PermissionError` if extracted as `0o644`.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 6
python tester.py 6
```

Use `python tester.py -v 6` if you want the full pytest assertion diff.
