---
order: 4
id: filesystem-isolation
title: Filesystem isolation
difficulty: medium
extension: base
estimate: 35
concepts:
  - rootfs
  - chroot
  - pivot_root
  - temporary directory
  - copy-on-write
test: test_04_filesystem_isolation.py
hints:
  - Create a temporary directory with `with tempfile.TemporaryDirectory(prefix='byo-docker-') as
    rootfs:` so it is always cleaned up when the container exits.
  - If `os.path.isdir(image)`, copy it into `rootfs` with `shutil.copytree(image, rootfs,
    symlinks=True, dirs_exist_ok=True)` so container writes never mutate the source image.
  - On Linux as root (`platform.system() == 'Linux' and os.geteuid() == 0`) with `--chroot`, call
    `os.chroot(rootfs)` and `os.chdir('/')` inside the child before exec, and set
    `BYO_CHROOT_MODE='kernel'` and `BYO_ROOTFS='/'`. Otherwise set `cwd=rootfs`,
    `BYO_ROOTFS=rootfs`, and `BYO_CHROOT_MODE='simulated'`.
  - On macOS/POSIX, `posix_spawn` resolves relative executable paths like `./greet.sh` against the
    *parent* cwd rather than `cwd=rootfs`. Resolve relative paths containing `/` against `rootfs`
    first.
ref_files:
  - app/main.py
check:
  question: Why do we copy a local image directory into a fresh temporary `rootfs` before running the
    command?
  options:
    - Files cannot be executed from the current directory
    - So mutations made inside the container never corrupt the source image or affect later runs
    - Temporary directories double disk throughput
  answer: 1
  explanation: Per-run writable scratch filesystems give containers ephemeral state while keeping the
    base image immutable.
---

A real container shouldn't see your host's working directory or modify the image it booted
from. Every container starts with a fresh **root filesystem (`rootfs`)** snapshot that is
discarded when the container exits.

## Your task

Extend `python -m app.main run [--chroot] <image> <command> [args...]` to:

1. Create a fresh temporary `rootfs` directory for each run and delete it when the command exits.
2. If `<image>` is a local directory path (`os.path.isdir(image)`), copy its contents into the
   temporary `rootfs` so mutations inside the container **never** modify the source image or
   the caller's working directory.
3. Run the command inside that isolated rootfs:
   - **On Linux as root with `--chroot`:** copy the command binary into `rootfs` if needed, call
     `os.chroot(rootfs)` + `os.chdir("/")` in the child before `exec`, and expose:
     - `BYO_ROOTFS=/`
     - `BYO_CHROOT_MODE=kernel`
   - **On macOS, Windows, or non-root Linux:** run with `cwd=rootfs` and expose:
     - `BYO_ROOTFS=<temp rootfs path>`
     - `BYO_CHROOT_MODE=simulated`
4. Resolve relative commands containing `/` (like `./greet.sh` or `bin/hello.sh`) against
   `rootfs` so scripts shipped inside the image execute cleanly.

## What you need to know

### Real Linux `chroot(2)` vs `pivot_root(2)` vs portable simulation

- **`chroot(2)`** changes a process's `/` directory. It requires root (`CAP_SYS_CHROOT`) on
  Linux. Inside a chroot jail, `/etc/app.txt` really refers to `<rootfs>/etc/app.txt`.
  However, `chroot` alone is **not** a complete security boundary — a privileged process can
  escape it unless combined with mount namespaces and `pivot_root(2)`.
- **`pivot_root(2)`** (what `runc` / Docker actually uses) swaps the mount namespace's root
  mount and unmounts the old host root entirely, preventing chroot escapes.
- **macOS / Windows / non-root:** macOS does not support Linux container namespaces, and
  non-root users cannot call `chroot(2)`. (Docker Desktop runs a hidden Linux VM on macOS and
  Windows!) In this stage, our portable fallback creates a real temporary rootfs snapshot,
  runs the process inside it with `cwd=rootfs`, cleans it up on exit, and **honestly** sets
  `BYO_CHROOT_MODE=simulated` instead of pretending to provide kernel containment.

> **Security honesty:** `cwd=rootfs` protects against accidental relative-path writes and
> image mutation during learning, but a process can still access absolute host paths like
> `/etc/passwd`. Never treat simulated mode as a security sandbox.

## Step by step

1. Parse an optional `--chroot` flag immediately after `run` (before `<image>`).
2. Wrap execution in `with tempfile.TemporaryDirectory(prefix="byo-docker-") as rootfs:`.
3. If `os.path.isdir(image)`, copy its contents into `rootfs` with `shutil.copytree(..., symlinks=True, dirs_exist_ok=True)`.
4. Check `kernel_capable = platform.system() == "Linux" and hasattr(os, "geteuid") and os.geteuid() == 0`.
5. If `use_chroot and kernel_capable`, copy the host binary into `rootfs` if absent, call
   `os.chroot(rootfs); os.chdir("/")` in the child before exec, and set `BYO_ROOTFS="/"` and
   `BYO_CHROOT_MODE="kernel"`.
6. Otherwise, resolve relative paths containing `/` inside `rootfs`, pass `cwd=rootfs`, and set
   `BYO_ROOTFS=rootfs`, `BYO_CHROOT_MODE="simulated"`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Running directly inside `<image>` instead of copying it** — mutating `marker.txt` or
  creating `ephemeral.txt` corrupts the source image.
- **Leaving temp directories behind** — use `with tempfile.TemporaryDirectory()` so cleanup runs
  even if the child fails.
- **Faking `BYO_CHROOT_MODE=kernel` on macOS** — always report `"simulated"` when real
  `os.chroot()` was not executed.
- **Forgetting the `posix_spawn` relative-path quirk** — `./greet.sh` with `cwd=rootfs` fails
  unless resolved to `os.path.abspath(os.path.join(rootfs, "./greet.sh"))` on non-chroot POSIX.

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 4
python tester.py 4
```

Use `python tester.py -v 4` if you want the full pytest assertion diff.
