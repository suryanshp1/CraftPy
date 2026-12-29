---
order: 16
id: create-append-only-directory
title: Create append-only directory
difficulty: easy
extension: persistence-aof
estimate: 15
concepts:
  - filesystem
  - os.makedirs
test: test_16_create_append_only_directory.py
hints:
  - Only create the directory when `appendonly == "yes"`.
  - Join paths with `os.path.join(directory, appenddirname)`.
ref_files:
  - app/aof.py
  - app/main.py
---

> **Extension:** `persistence-aof` — builds on the base server.

Create the append-only directory `<dir>/<appenddirname>` on startup when `--appendonly yes`.

## What you need to know

Redis 7 stores multi-part AOF files inside a dedicated subdirectory under `--dir`. Use `os.makedirs(aof_dir, exist_ok=True)` so repeated restarts stay idempotent.

## Wire format example

```text
mkdir -p <dir>/<appenddirname>
```

## Step by step

1. Implement **Create append-only directory** in `app/aof.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Append only write commands in canonical RESP array form; during replay, process commands sequentially without replying back to a socket client.
3. Update `app/aof.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 16`.
4. Confirm your implementation covers these test cases: `create aof directory`.
5. Run `python tester.py 16` to confirm every earlier base and `persistence-aof` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 16
```

## Common mistakes

- Crashing on restart when the directory already exists (use `exist_ok=True`).
