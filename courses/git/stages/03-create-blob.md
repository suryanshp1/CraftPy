---
order: 3
id: create-blob
title: Create a blob object
difficulty: medium
extension: base
estimate: 25
concepts:
  - SHA-1 hashing
  - zlib compression
  - object writing
test: test_03_create_blob.py
hints:
  - Read the file in binary mode (`Path(path).read_bytes()`), not text mode — otherwise Windows line
    endings or non-UTF-8 bytes will alter the SHA-1.
  - Build `store = f"blob {len(data)}\0".encode("ascii") + data` and hash `store` (the uncompressed
    header + body), NOT just `data`.
  - Create the 2-char subdirectory with `path.parent.mkdir(parents=True, exist_ok=True)` before
    writing `zlib.compress(store)`.
  - |-
    ```python
    import hashlib, zlib
    from pathlib import Path

    data = Path(file_path).read_bytes()
    store = f"blob {len(data)}\0".encode("ascii") + data
    sha = hashlib.sha1(store).hexdigest()
    out = Path(".git/objects") / sha[:2] / sha[2:]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(zlib.compress(store))
    print(sha)
    ```
ref_files:
  - app/main.py
check:
  question: If two files have identical content but different filenames, how many blob objects does
    Git store?
  options:
    - Two separate blobs
    - One blob, because blobs are content-addressed and store no filename
    - Zero until committed twice
  answer: 1
  explanation: Git hashes `blob <len>\0<content>` only; filenames live in tree objects, so identical
    content deduplicates automatically.
---

Now you'll reverse Stage 2: take a file from disk, compute its Git object hash, compress it, and
store it inside `.git/objects/`.

## Your task

Implement `hash-object -w <file>`:

```bash
python -m app.main hash-object -w hello.txt
```

1. Read the file's raw bytes.
2. Construct the Git blob payload `blob <size>\0<bytes>`.
3. Compute the 40-character lowercase hex SHA-1 digest of that uncompressed payload.
4. Compress it with zlib and write it to `.git/objects/<sha[:2]>/<sha[2:]>`.
5. Print the 40-character SHA-1 hash followed by a newline.

## What you need to know

Git is a **content-addressable filesystem**: the address (filename inside `.git/objects/`) is
derived from the content itself via SHA-1.

Two huge consequences follow for free:

- **Automatic deduplication** — if 100 commits keep the same `LICENSE` file, Git stores only one blob.
- **Integrity checking** — changing even a single bit in a file changes the entire 40-character SHA-1 hash.

Note the order of operations:

```
raw file bytes ──▶ prepend "blob <len>\0" ──▶ SHA-1 (the address!)
                                           └──▶ zlib.compress (the bytes on disk)
```

Never hash the zlib-compressed bytes! Zlib output can vary by compression level and OS version,
whereas the SHA-1 of the uncompressed `<type> <size>\0<content>` is always identical everywhere.

## Step by step

1. Write a reusable helper `write_object(obj_type: str, content: bytes) -> str` — you will reuse it for trees (Stage 5) and commits (Stage 6).
2. Read the target file with `read_bytes()`.
3. Call `write_object("blob", data)` and print the returned hex SHA-1.
4. Bonus: make `-w` optional so `hash-object <file>` prints the hash without writing when `-w` is omitted.

## Try it yourself

```bash
echo "hello world" > hello.txt
python -m app.main hash-object -w hello.txt
python -m app.main cat-file -p <sha-printed-above>
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Hashing only the file contents** — you must include the `blob <size>\0` header before hashing.
- **Using `len(str)` instead of `len(bytes)`** — for UTF-8 characters like `é` or emojis, byte length is larger than character length. Always measure `len(data)` on `bytes`.
- **Forgetting `mkdir(parents=True, exist_ok=True)`** — the `.git/objects/<aa>/` subfolder won't exist yet for a new prefix.
