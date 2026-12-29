---
order: 5
id: process-isolation
title: Process isolation
difficulty: medium
extension: base
estimate: 35
concepts:
  - PID namespace
  - CLONE_NEWPID
  - unshare
  - fork
  - POSIX session
test: test_05_process_isolation.py
hints:
  - On Linux, `CLONE_NEWPID = 0x20000000`. Call `ctypes.CDLL(None,
    use_errno=True).unshare(CLONE_NEWPID)` **before** `os.fork()` — only the child enters the new
    namespace as PID 1.
  - In the forked child, replace the process image with `os.execvpe(argv[0], argv, env)`. In the
    parent, call `os.waitpid(pid, 0)` and decode the status with `os.WIFEXITED` / `os.WEXITSTATUS` /
    `os.WIFSIGNALED` / `os.WTERMSIG`.
  - On macOS, Windows, or unprivileged Linux (where `unshare` is unavailable or fails with `EPERM`),
    set `start_new_session=True` on POSIX so the child leads its own session/process group, and
    honestly report `BYO_PID_NS_MODE='simulated'` alongside `BYO_PID_NS='1'` and `BYO_PID='1'`.
ref_files:
  - app/main.py
check:
  question: Inside a new Linux PID namespace (`CLONE_NEWPID`), what PID does the container’s entry
    command receive?
  options:
    - Its host PID unchanged
    - PID 1
    - PID 1000
  answer: 1
  explanation: The first process created in a fresh PID namespace sees itself as PID 1 and cannot see
    or signal processes outside that namespace.
---

Inside a Docker container, running `ps` shows your main program as **PID 1** — not PID 48291.
On Linux, the kernel achieves this with a **PID namespace** (`CLONE_NEWPID`).

## Your task

Add process isolation to your container runner:

- Set `BYO_PID_NS=1` and `BYO_PID=1` in the container environment.
- **On Linux as root** (when `unshare(CLONE_NEWPID)` succeeds):
  - Call `libc.unshare(0x20000000)` followed by `os.fork()` so the child actually runs as
    **kernel PID 1** (`os.getpid() == 1`).
  - Set `BYO_PID_NS_MODE=kernel`.
  - Wait for the child with `os.waitpid()` and propagate its exact exit code or `128 + signal`.
- **On macOS, Windows, or non-root Linux** (or when `unshare` fails):
  - Spawn the child with `start_new_session=True` on POSIX so it gets its own session ID and
    process group (isolated from the parent's controlling terminal signals).
  - Honestly report `BYO_PID_NS_MODE=simulated` (do **not** claim kernel isolation).
- Keep `stdout`, `stderr`, and exit codes completely intact (no banners on `stdout`!).

## What you need to know

### The `unshare(CLONE_NEWPID)` subtlety

On Linux, calling `unshare(CLONE_NEWPID)` does **not** change the calling process's own PID.
Instead, it changes the PID namespace for **future children**:

```python
CLONE_NEWPID = 0x20000000
libc = ctypes.CDLL(None, use_errno=True)
if libc.unshare(CLONE_NEWPID) == 0:
    pid = os.fork()
    if pid == 0:
        # Here, os.getpid() == 1 inside the new PID namespace!
        os.execvpe(argv[0], argv, env)
```

In a full runtime like `runc`, you also mount a fresh `/proc` inside a mount namespace
(`CLONE_NEWNS`) so tools like `ps` and `top` only see processes in the container namespace
instead of the host's `/proc`.

### What simulated mode isolates — and what it does NOT

On macOS and unprivileged Linux, `start_new_session=True` calls `setsid(2)` in the child,
giving each container invocation its own **session ID (`sid == pid`)** and **process group**.
That provides real POSIX session isolation for job control and terminal signals, **but it is
NOT a Linux PID namespace security boundary**: the child can still inspect host PIDs and send
signals to processes owned by the same user.

Being explicit about `BYO_PID_NS_MODE="kernel"` vs `"simulated"` keeps our mental model — and
our code — completely honest.

## Step by step

1. Define `CLONE_NEWPID = 0x20000000`.
2. Write a helper `_try_linux_unshare_pid()` using `ctypes.CDLL(None, use_errno=True).unshare`.
3. Only attempt kernel isolation when `platform.system() == "Linux"`, `os.geteuid() == 0`, and
   `BYO_DISABLE_UNSHARE != "1"`.
4. If `unshare` returns `0`, `fork()`, optionally `chroot()` + `chdir("/")`, then `os.execvpe()`.
   In the parent, call `os.waitpid(pid, 0)` and convert the wait status to an exit code.
5. Otherwise, set `BYO_PID_NS_MODE="simulated"`, `BYO_PID_NS="1"`, `BYO_PID="1"`, and run via
   `subprocess.run(..., start_new_session=True)` on POSIX.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Expecting `os.getpid()` to become `1` right after `unshare()`** — only the *child* created
  after `unshare(CLONE_NEWPID)` gets PID 1.
- **Printing `"Using simulated PID namespace"` to `stdout`** — breaks Stage 2's exact stdout
  contract. Communicate mode via `BYO_PID_NS_MODE`.
- **Forgetting `os.waitpid()` after `os.fork()`** — exits early and leaves a zombie process.
- **Calling `sys.exit()` in a forked child on exec failure** — always call `os._exit(127)` so
  Python doesn't flush parent buffers or run parent `finally` / `TemporaryDirectory` cleanup!

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 5
python tester.py 5
```

Use `python tester.py -v 5` if you want the full pytest assertion diff.
