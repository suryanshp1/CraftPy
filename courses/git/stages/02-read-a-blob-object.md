---
order: 2
id: read-a-blob-object
title: Read a blob object
difficulty: medium
extension: base
estimate: 30
concepts:
- content-addressable storage
- zlib
- binary I/O
test: test_02_read_blob.py
hints:
- An object with SHA-1 `ab1234...` is stored at `.git/objects/ab/1234...` (first 2 chars are the folder,
  remaining 38 chars are the filename).
- Decompress with `zlib.decompress(raw_bytes)`. Split on the first null byte using `data.partition(b"\x00")`
  — do NOT decode binary bytes as UTF-8 before splitting.
- Write the payload with `sys.stdout.buffer.write(content)` instead of `print(...)`, because `print()`
  appends a newline and only accepts `str`.
- '```python

  import sys, zlib

  from pathlib import Path


  sha = sys.argv[3]  # cat-file -p <sha>

  raw = zlib.decompress((Path(".git/objects") / sha[:2] / sha[2:]).read_bytes())

  _header, _sep, content = raw.partition(b"\x00")

  sys.stdout.buffer.write(content)

  ```'
ref_files:
- app/main.py
check:
  question: What header is prepended to raw file bytes before hashing and zlib-compressing a Git blob?
  options:
  - '`file <size>\n`'
  - '`blob <byte-length>\x00`'
  - '`git-blob:<size>:`'
  answer: 1
  explanation: Git hashes `b"blob " + str(len(data)).encode() + b"\x00" + data` with SHA-1 and stores
    the zlib-compressed result.
---

Git stores file contents as **blob** objects (short for *binary large object*). A blob does not
even know the file's name or permissions — only its raw bytes.

## Your task

Implement `cat-file -p <object-sha>`:

```bash
python -m app.main cat-file -p 557db03de997c86a4a028e1ebd3a1ceb225be238
```

Read the object from `.git/objects/<first 2 chars>/<remaining 38 chars>`, decompress it, strip
the Git object header, and write the **exact raw bytes** of the object to stdout (with no extra
newline).

## What you need to know

Every loose Git object on disk follows this format:

```
<type> <size>\0<content>
```

For a blob containing `hello world\n` (12 bytes), the uncompressed bytes are:

```
b"blob 12\x00hello world\n"
```

Then Git compresses that entire byte sequence with **zlib** and saves it at:

```
.git/objects/<sha[:2]>/<sha[2:]>
```

Why split the first 2 characters into a subdirectory? Older filesystems get slow when a single
directory holds hundreds of thousands of files. Splitting on the first hex byte spreads objects
across 256 buckets (`00`–`ff`).

## Step by step

1. Parse `cat-file -p <sha>` from `sys.argv`.
2. Build the path `.git/objects/<sha[:2]>/<sha[2:]>` and read its raw bytes.
3. Decompress those bytes with `zlib.decompress(...)`.
4. Partition on the **first** `b"\x00"` byte so any null bytes *inside* the file survive intact.
5. Optionally validate the header (`obj_type, size_str = header.decode("ascii").split(" ", 1)` and `assert len(content) == int(size_str)`).
6. Write `content` directly to `sys.stdout.buffer.write(content)`.

## Try it yourself

If you have real `git` installed, you can compare your output against it:

```bash
mkdir /tmp/git-blob-test && cd /tmp/git-blob-test
git init
echo -n "hello git" | git hash-object -w --stdin
python -m app.main cat-file -p <sha-from-above>
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using `print(content.decode())`** — this breaks on binary files (including null bytes!) and adds a trailing `\n` that corrupts the output.
- **Splitting with `.split(b"\x00")`** — if a binary file contains `b"\x00"`, you lose everything after the first null byte in the file! Always use `.partition(b"\x00")` or `.split(b"\x00", 1)`.
- **Using `gzip` instead of `zlib`** — Git uses raw zlib (`zlib.decompress`), not the gzip file wrapper.
