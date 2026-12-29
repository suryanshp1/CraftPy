---
order: 18
id: create-manifest-file
title: Create manifest file
difficulty: easy
extension: persistence-aof
estimate: 15
concepts:
  - AOF manifest
  - metadata
test: test_18_create_manifest_file.py
hints:
  - Create `<appendfilename>.manifest` only when missing so custom manifests stay intact.
  - Use `type i` for incremental files.
ref_files:
  - app/aof.py
  - app/main.py
---

> **Extension:** `persistence-aof` — builds on the base server.

Create `<appendfilename>.manifest` referencing the initial incremental AOF file.

## What you need to know

The manifest file tells Redis which base/incremental AOF segments to replay and in what order. Write `file <appendfilename>.1.incr.aof seq 1 type i\n` if the manifest does not yet exist.

## Wire format example

```text
file appendonly.aof.1.incr.aof seq 1 type i\n
```

## Step by step

1. Implement **Create manifest file** in `app/aof.py` (wired from `app/main.py`), keeping startup flags, socket state, and file I/O clean and non-blocking.
2. Append only write commands in canonical RESP array form; during replay, process commands sequentially without replying back to a socket client.
3. Update `app/aof.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 18`.
4. Confirm your implementation covers these test cases: `create aof manifest`.
5. Run `python tester.py 18` to confirm every earlier base and `persistence-aof` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 18
```

## Common mistakes

- Hardcoding `appendonly.aof.1.incr.aof` instead of using the configured `--appendfilename`.
