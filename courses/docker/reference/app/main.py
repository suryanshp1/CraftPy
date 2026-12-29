"""Reference solution for Build your own Docker (all 6 stages, stdlib only)."""

from __future__ import annotations

import ctypes
import hashlib
import io
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.error
import urllib.parse
import urllib.request

CLONE_NEWPID = 0x20000000
ACCEPT_MANIFEST = (
    "application/vnd.docker.distribution.manifest.v2+json, "
    "application/vnd.oci.image.manifest.v1+json"
)
_AUTH_PARAM_RE = re.compile(r'(\w+)="([^"]*)"')


def parse_cli(argv: list[str]) -> tuple[bool, str, str, list[str]]:
    """Parse `run [--chroot] <image> <command> [args...]` without eating child flags."""
    if not argv or argv[0] != "run":
        raise SystemExit("Usage: python -m app.main run [--chroot] <image> <command> [args...]")

    idx = 1
    use_chroot = False
    while idx < len(argv) and argv[idx].startswith("--"):
        opt = argv[idx]
        if opt == "--chroot":
            use_chroot = True
            idx += 1
        elif opt == "--":
            idx += 1
            break
        else:
            raise SystemExit(f"Unknown option: {opt}")

    if idx + 1 >= len(argv):
        raise SystemExit("Usage: python -m app.main run [--chroot] <image> <command> [args...]")

    return use_chroot, argv[idx], argv[idx + 1], argv[idx + 2 :]


def parse_registry_ref(image: str) -> tuple[str, str, str] | None:
    """Return (base_url, repo, tag) if `image` refers to a Docker Registry v2 image."""
    if image.startswith(("http://", "https://")):
        parsed = urllib.parse.urlsplit(image)
        if not parsed.netloc:
            raise ValueError(f"Invalid registry URL: {image!r}")
        base_url = f"{parsed.scheme}://{parsed.netloc}"
        path = parsed.path.lstrip("/")
    elif os.path.isdir(image):
        return None
    elif "/" in image:
        host, rest = image.split("/", 1)
        if "." not in host and ":" not in host:
            return None
        scheme = "http" if host.startswith(("127.0.0.1", "localhost", "[::1]")) else "https"
        base_url = f"{scheme}://{host}"
        path = rest
    else:
        return None

    if not path:
        raise ValueError(f"Missing repository name in image reference: {image!r}")

    last_segment = path.rsplit("/", 1)[-1]
    if ":" in last_segment:
        repo, tag = path.rsplit(":", 1)
    else:
        repo, tag = path, "latest"
    if not repo or not tag:
        raise ValueError(f"Invalid repository or tag in image reference: {image!r}")
    return base_url, repo, tag


def _http_get(url: str, headers: dict[str, str] | None = None) -> bytes:
    req = urllib.request.Request(url, headers=headers or {}, method="GET")
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read()


def _parse_bearer_challenge(header: str) -> dict[str, str] | None:
    if not header or not header.lower().startswith("bearer "):
        return None
    params = dict(_AUTH_PARAM_RE.findall(header[len("Bearer ") :]))
    if "realm" not in params:
        return None
    return params


def _fetch_bearer_token(challenge: dict[str, str]) -> str:
    parsed = urllib.parse.urlsplit(challenge["realm"])
    query = dict(urllib.parse.parse_qsl(parsed.query))
    for key in ("service", "scope"):
        if key in challenge:
            query[key] = challenge[key]
    token_url = urllib.parse.urlunsplit(
        (parsed.scheme, parsed.netloc, parsed.path, urllib.parse.urlencode(query), parsed.fragment)
    )
    payload = json.loads(_http_get(token_url).decode("utf-8"))
    token = payload.get("token") or payload.get("access_token")
    if not token:
        raise ValueError("Registry token endpoint did not return a token.")
    return str(token)


def _verify_sha256(data: bytes, digest: str) -> None:
    if not digest.startswith("sha256:"):
        raise ValueError(f"Unsupported digest algorithm: {digest!r}")
    expected = digest.split(":", 1)[1].lower()
    actual = hashlib.sha256(data).hexdigest().lower()
    if actual != expected:
        raise ValueError(f"Digest mismatch: expected {expected}, got {actual}")


def _is_within(target: str, root: str) -> bool:
    try:
        return os.path.commonpath([root, target]) == root
    except ValueError:
        return False


def safe_extract_tar_gz(blob: bytes, rootfs: str) -> None:
    """Safely extract a gzipped tar layer into `rootfs`, blocking path traversal."""
    rootfs_real = os.path.realpath(rootfs)
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as tar:
        for member in tar.getmembers():
            name = member.name
            if not name or name == ".":
                continue
            if name.startswith("/") or os.path.isabs(name):
                raise ValueError(f"Unsafe absolute path in image layer: {name!r}")

            norm_parts = name.replace("\\", "/").split("/")
            if ".." in norm_parts:
                raise ValueError(f"Unsafe path traversal in image layer: {name!r}")

            dest_lexical = os.path.normpath(os.path.join(rootfs_real, name))
            if not _is_within(dest_lexical, rootfs_real):
                raise ValueError(f"Layer entry escapes rootfs: {name!r}")

            parent_real = os.path.realpath(os.path.dirname(dest_lexical))
            if not _is_within(parent_real, rootfs_real):
                raise ValueError(f"Layer parent escapes rootfs: {name!r}")
            dest = os.path.join(parent_real, os.path.basename(dest_lexical))

            if member.isdev() or member.isfifo():
                raise ValueError(f"Unsupported special file in image layer: {name!r}")

            if member.isdir():
                os.makedirs(dest, exist_ok=True)
                continue

            os.makedirs(parent_real, exist_ok=True)

            if member.issym():
                linkname = member.linkname
                if not linkname or linkname.startswith("/") or os.path.isabs(linkname):
                    raise ValueError(f"Unsafe absolute symlink in image layer: {name!r} -> {linkname!r}")
                target_real = os.path.realpath(os.path.join(parent_real, linkname))
                if not _is_within(target_real, rootfs_real):
                    raise ValueError(f"Symlink escapes rootfs: {name!r} -> {linkname!r}")
                if os.path.lexists(dest):
                    if os.path.isdir(dest) and not os.path.islink(dest):
                        shutil.rmtree(dest)
                    else:
                        os.unlink(dest)
                os.symlink(linkname, dest)
                continue

            if member.islnk():
                linkname = member.linkname
                if not linkname or linkname.startswith("/") or os.path.isabs(linkname):
                    raise ValueError(f"Unsafe absolute hardlink in image layer: {name!r} -> {linkname!r}")
                target_real = os.path.realpath(os.path.join(rootfs_real, linkname))
                if not _is_within(target_real, rootfs_real):
                    raise ValueError(f"Hardlink escapes rootfs: {name!r} -> {linkname!r}")
                if os.path.lexists(dest):
                    os.unlink(dest)
                os.link(target_real, dest)
                continue

            if member.isfile():
                if os.path.lexists(dest):
                    if os.path.isdir(dest) and not os.path.islink(dest):
                        shutil.rmtree(dest)
                    else:
                        os.unlink(dest)
                src = tar.extractfile(member)
                if src is None:
                    continue
                with src, open(dest, "wb") as out:
                    shutil.copyfileobj(src, out)
                # Preserve normal permission bits without setuid/setgid/sticky.
                os.chmod(dest, member.mode & 0o777)


def pull_image_into_rootfs(base_url: str, repo: str, tag: str, rootfs: str) -> None:
    """Pull a manifest and its gzipped tar layers from a Docker Registry v2 server."""
    manifest_url = f"{base_url}/v2/{repo}/manifests/{tag}"
    headers = {"Accept": ACCEPT_MANIFEST}

    try:
        manifest_bytes = _http_get(manifest_url, headers)
    except urllib.error.HTTPError as exc:
        if exc.code != 401:
            raise RuntimeError(f"Failed to fetch manifest ({exc.code}) from {manifest_url}") from exc
        challenge = _parse_bearer_challenge(exc.headers.get("WWW-Authenticate", ""))
        if not challenge:
            raise RuntimeError("Registry returned 401 without a supported Bearer challenge.") from exc
        token = _fetch_bearer_token(challenge)
        headers["Authorization"] = f"Bearer {token}"
        manifest_bytes = _http_get(manifest_url, headers)

    manifest = json.loads(manifest_bytes.decode("utf-8"))
    layers = manifest.get("layers")
    if not isinstance(layers, list):
        raise ValueError("Image manifest is missing a 'layers' list.")

    for layer in layers:
        digest = layer.get("digest", "")
        if not digest.startswith("sha256:"):
            raise ValueError(f"Layer is missing a valid sha256 digest: {digest!r}")
        blob_url = f"{base_url}/v2/{repo}/blobs/{digest}"
        blob = _http_get(blob_url, headers)
        _verify_sha256(blob, digest)
        safe_extract_tar_gz(blob, rootfs)


def _try_linux_unshare_pid() -> int:
    try:
        libc = ctypes.CDLL(None, use_errno=True)
        return int(libc.unshare(CLONE_NEWPID))
    except (OSError, AttributeError):
        return -1


def _can_kernel_isolate() -> bool:
    return (
        platform.system() == "Linux"
        and hasattr(os, "geteuid")
        and os.geteuid() == 0
        and os.environ.get("BYO_DISABLE_UNSHARE") != "1"
    )


def _copy_binary_for_chroot(command: str, rootfs: str) -> str:
    """Copy a host command into the chroot tree when it is not already present."""
    src = command if os.path.isabs(command) else shutil.which(command)
    if not src or not os.path.isfile(src):
        return command
    dest = os.path.join(rootfs, src.lstrip("/"))
    if not os.path.exists(dest):
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copy2(src, dest)
    return src


def _resolve_command(command: str, rootfs: str, *, do_chroot: bool) -> str:
    if do_chroot:
        candidate = os.path.join(rootfs, command.lstrip("/"))
        if os.path.exists(candidate):
            return "/" + command.lstrip("/")
        return _copy_binary_for_chroot(command, rootfs)

    # On macOS/Linux, posix_spawn resolves relative paths containing '/' against the
    # parent cwd rather than the child's cwd; resolve them inside rootfs explicitly.
    if not os.path.isabs(command) and ("/" in command or os.sep in command):
        candidate = os.path.join(rootfs, command)
        if os.path.isfile(candidate):
            return os.path.abspath(candidate)
    return command


def _wait_status_to_exit_code(status: int) -> int:
    if os.WIFEXITED(status):
        return os.WEXITSTATUS(status)
    if os.WIFSIGNALED(status):
        return 128 + os.WTERMSIG(status)
    return 1


def execute_in_container(
    rootfs: str,
    command: str,
    cmd_args: list[str],
    *,
    use_chroot: bool,
) -> int:
    """Run `command` inside `rootfs` with honest FS & PID isolation semantics."""
    kernel_capable = _can_kernel_isolate()
    do_chroot = bool(use_chroot and kernel_capable)
    resolved_cmd = _resolve_command(command, rootfs, do_chroot=do_chroot)
    argv = [resolved_cmd, *cmd_args]

    env = dict(os.environ)
    env["BYO_ROOTFS"] = "/" if do_chroot else rootfs
    env["BYO_CHROOT_MODE"] = "kernel" if do_chroot else "simulated"

    if kernel_capable and _try_linux_unshare_pid() == 0:
        env["BYO_PID_NS"] = "1"
        env["BYO_PID_NS_MODE"] = "kernel"
        env["BYO_PID"] = "1"
        pid = os.fork()
        if pid == 0:
            try:
                if do_chroot:
                    os.chroot(rootfs)
                    os.chdir("/")
                else:
                    os.chdir(rootfs)
                os.execvpe(argv[0], argv, env)
            except FileNotFoundError:
                print(f"{command}: command not found", file=sys.stderr)
                os._exit(127)
            except PermissionError as exc:
                print(f"{command}: {exc}", file=sys.stderr)
                os._exit(126)
            except Exception as exc:  # noqa: BLE001
                print(f"container exec failed: {exc}", file=sys.stderr)
                os._exit(1)
        _, status = os.waitpid(pid, 0)
        return _wait_status_to_exit_code(status)

    # Portable fallback (macOS, Windows, unprivileged Linux):
    # Clearly report simulated isolation rather than claiming kernel namespaces.
    env["BYO_PID_NS"] = "1"
    env["BYO_PID_NS_MODE"] = "simulated"
    env["BYO_PID"] = "1"

    kwargs: dict = {"cwd": rootfs, "env": env}
    if os.name == "posix":
        kwargs["start_new_session"] = True

    try:
        completed = subprocess.run(argv, **kwargs)
    except FileNotFoundError:
        print(f"{command}: command not found", file=sys.stderr)
        return 127
    except PermissionError as exc:
        print(f"{command}: {exc}", file=sys.stderr)
        return 126

    if completed.returncode < 0:
        return 128 + (-completed.returncode)
    return completed.returncode


def main() -> None:
    use_chroot, image, command, cmd_args = parse_cli(sys.argv[1:])

    try:
        with tempfile.TemporaryDirectory(prefix="byo-docker-") as rootfs:
            reg_ref = parse_registry_ref(image)
            if reg_ref is not None:
                base_url, repo, tag = reg_ref
                pull_image_into_rootfs(base_url, repo, tag, rootfs)
            elif os.path.isdir(image):
                shutil.copytree(image, rootfs, symlinks=True, dirs_exist_ok=True)

            exit_code = execute_in_container(rootfs, command, cmd_args, use_chroot=use_chroot)
    except Exception as exc:  # noqa: BLE001
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
