---
order: 4
id: read-tree
title: Read a tree object
difficulty: medium
extension: base
estimate: 35
concepts:
  - binary parsing
  - tree objects
  - raw SHA-1 bytes
test: test_04_read_tree.py
hints:
  - After stripping the `tree <size>\0` header, loop while `pos < len(content)`.
  - Each entry has the layout `<mode> <name>\0<20 raw SHA bytes>`. Note that the SHA is **20 raw
    binary bytes**, NOT 40 hex characters!
  - Convert raw bytes to a hex string with `raw_sha.hex()`.
  - |-
    ```python
    pos = 0
    while pos < len(content):
        space = content.index(b" ", pos)
        nul = content.index(b"\x00", space + 1)
        mode = content[pos:space].decode("ascii")
        name = content[space + 1 : nul].decode("utf-8")
        sha_hex = content[nul + 1 : nul + 21].hex()
        print(name)
        pos = nul + 21
    ```
ref_files:
  - app/main.py
check:
  question: In a Git tree object entry, how many bytes store the referenced object SHA-1?
  options:
    - 40 ASCII hex characters
    - 20 raw binary bytes
    - 32 raw bytes
  answer: 1
  explanation: Tree entries store raw 20-byte binary SHA-1 digests right after the `\0` byte
    terminating the filename, saving half the space.
---

Blobs store file contents, not filenames. **Tree** objects are Git's directories: they map
permissions and filenames to blobs (files) or other trees (subdirectories).

## Your task

Implement `ls-tree --name-only <tree-sha>`:

```bash
python -m app.main ls-tree --name-only 4b825dc642cb6eb9a060e54bf8d69288fbee4904
```

Read and decompress the tree object, parse its entries in order, and print each entry's name on
its own line.

## What you need to know

After stripping the outer `tree <size>\0` header, a tree's body is a sequence of binary entries
packed back-to-back with no newline separator:

```
<mode> <name>\0<20-byte-sha1><mode> <name>\0<20-byte-sha1>...
```

For example:

```
100644 alpha.txt\0<20 bytes>40000 dir1\0<20 bytes>100755 run.sh\0<20 bytes>
```

Common Git entry modes:

| Mode | Meaning |
|------|---------|
| `100644` | Regular file |
| `100755` | Executable file |
| `120000` | Symbolic link |
| `40000` | Directory (note: **5 digits**, no leading zero in the stored tree!) |

Because the SHA-1 is stored as **20 raw bytes** (half the size of a 40-char hex string), you
cannot decode the whole tree body as UTF-8 — raw hash bytes are arbitrary values from `0x00` to
`0xff`.

## Step by step

1. Reuse your `read_object(sha)` helper from Stage 2.
2. Verify the object type is `"tree"`.
3. Loop with an index `pos = 0`:
   - Find the next space byte `b" "` after `pos` → slice `mode`.
   - Find the next null byte `b"\x00"` after `space + 1` → slice `name`.
   - Read the exact next 20 bytes → `raw_sha.hex()`.
   - Advance `pos = nul + 21`.
4. With `--name-only`, print each `name`. (Bonus: without `--name-only`, print `<mode.zfill(6)> <type> <sha>\t<name>`.)

## Try it yourself

If you have real `git`, create a commit and inspect its tree with both tools:

```bash
git rev-parse HEAD^{tree}
python -m app.main ls-tree --name-only <tree-sha>
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Expecting 40 hex characters instead of 20 raw bytes** — tree entries store binary `sha1.digest()`, not `sha1.hexdigest()`.
- **Advancing `pos` to `nul + 20` instead of `nul + 21`** — the null byte itself is at index `nul`, so the 20 SHA bytes occupy `nul + 1` through `nul + 20` (inclusive), and the next entry starts at `nul + 21`.
- **Splitting on `b"\x00"`** — a raw 20-byte SHA-1 can legitimately contain `0x00`! Always slice exactly 20 bytes after `nul`.
