---
order: 7
id: clone-a-repository
title: Clone a repository
difficulty: hard
extension: base
estimate: 90
concepts:
  - Git Smart HTTP v1
  - pkt-line
  - packfile v2
  - delta encoding
test: test_07_clone.py
hints:
  - Use `urllib.request` from the standard library to call `GET
    {url}/info/refs?service=git-upload-pack` and `POST {url}/git-upload-pack`.
  - In the packfile, **do not** use `zlib.decompress(pack[pos:])` because it doesn't tell you how
    many compressed bytes were consumed. Use `decomp = zlib.decompressobj()`, decompress, then
    advance `pos` by `len(pack) - pos - len(decomp.unused_data)`.
  - Verify the packfile integrity by checking `hashlib.sha1(pack[:-20]).digest() == pack[-20:]`.
  - |-
    Reading the variable-length object header in a packfile:
    ```python
    b = pack[pos]; pos += 1
    obj_type = (b >> 4) & 0x07
    size = b & 0x0F
    shift = 4
    while b & 0x80:
        b = pack[pos]; pos += 1
        size |= (b & 0x7F) << shift
        shift += 7
    ```
ref_files:
  - app/main.py
check:
  question: Why does Git transfer a packfile during `git clone` instead of fetching objects one HTTP
    request at a time?
  options:
    - Loose objects cannot contain commit messages
    - Packfiles bundle objects in one stream with zlib + delta compression, eliminating thousands of
      HTTP round trips
    - Smart HTTP v1 forbids loose objects
  answer: 1
  explanation: Packing + delta encoding drastically shrinks transfer size and turns N round trips into
    a single streaming download.
---

Everything you built so far comes together here. You will speak the **real Git Smart HTTP v1
protocol**, download and parse a binary **Git packfile (v2)**, unpack every commit, tree, and
blob into `.git/objects/`, and check out the working tree.

The test suite spins up a **100% offline local Git Smart HTTP v1 server** on `127.0.0.1` so
everything runs deterministically without internet access — using the exact same wire format
that GitHub, GitLab, and real `git clone` use.

## Your task

Implement `clone <url> <dir>`:

```bash
python -m app.main clone http://127.0.0.1:8123/sample/repo my-clone
```

1. Create `<dir>/.git/` with `objects/`, `refs/heads/`, and `HEAD`.
2. Discover the remote `HEAD` commit hash via Smart HTTP v1.
3. Request the packfile containing that commit's full history.
4. Unpack every object in the packfile into `<dir>/.git/objects/`.
5. Write the branch ref (e.g. `.git/refs/heads/main`) and `.git/HEAD` (`ref: refs/heads/main\n`).
6. Read the `HEAD` commit → root tree → recursively write every file and subdirectory into `<dir>/` (preserving executable mode `100755` on POSIX).

## What you need to know

### 1. pkt-line framing

Git's HTTP protocol frames every line with a **4-character hex length prefix** that includes the
4 length bytes themselves. `0000` is a special **flush packet** marking the end of a section:

```
001e# service=git-upload-pack\n
0000
0062<40-char-sha> HEAD\0symref=HEAD:refs/heads/main agent=byo-git/1.0\n
003f<40-char-sha> refs/heads/main\n
0000
```

Helper to encode a pkt-line:

```python
def pkt_line(payload: bytes) -> bytes:
    return f"{len(payload) + 4:04x}".encode("ascii") + payload
```

### 2. Smart HTTP v1 exchange

Two HTTP calls do the entire clone:

1. **Discover refs** — `GET {url}/info/refs?service=git-upload-pack`
   - Parse pkt-lines, skip `0000` and `# service=...`
   - Strip optional `\0capabilities...` from the first ref line (check for `symref=HEAD:refs/heads/...`)
   - Extract the 40-char `HEAD` commit SHA-1.
2. **Fetch packfile** — `POST {url}/git-upload-pack`
   - Header: `Content-Type: application/x-git-upload-pack-request`
   - Body:
     ```python
     pkt_line(f"want {head_sha}\n".encode("ascii")) + b"0000" + pkt_line(b"done\n")
     ```
   - The response starts with `0008NAK\n`, immediately followed by the binary `PACK` stream.

### 3. Packfile v2 binary format

```
┌────────────┬────────────┬──────────────┬─────────────────────────┬──────────────┐
│ b"PACK"    │ version    │ object count │ N packed objects ...    │ SHA-1 trailer│
│ (4 bytes)  │ (u32 BE=2) │ (u32 BE)     │ (header + zlib stream)  │ (20 bytes)   │
└────────────┴────────────┴──────────────┴─────────────────────────┴──────────────┘
```

Each object starts with a variable-length header:

- **First byte**:
  - Bit 7 (`0x80`): continuation bit (`1` = another size byte follows)
  - Bits 6–4 (`(b >> 4) & 0x07`): object type ID
  - Bits 3–0 (`b & 0x0F`): lowest 4 bits of the uncompressed size
- **Continuation bytes** (while previous byte's MSB is `1`):
  - Bit 7: continuation bit
  - Bits 6–0: next 7 bits of size (little-endian)

Object type IDs:

| ID | Type | Notes |
|----|------|-------|
| `1` | `OBJ_COMMIT` | Commit object body |
| `2` | `OBJ_TREE` | Tree object body |
| `3` | `OBJ_BLOB` | Blob object body |
| `4` | `OBJ_TAG` | Annotated tag body |
| `6` | `OBJ_OFS_DELTA` | Delta against an earlier object at a negative byte offset |
| `7` | `OBJ_REF_DELTA` | Delta against an object identified by a 20-byte base SHA-1 |

Immediately after the header is a **zlib-compressed stream**. Use `zlib.decompressobj()` so
`decomp.unused_data` tells you where the next object starts!

### 4. Bonus: how `OBJ_OFS_DELTA` and `OBJ_REF_DELTA` work

Our offline test server sends full `OBJ_COMMIT`, `OBJ_TREE`, and `OBJ_BLOB` objects so you can
master the protocol cleanly. Real servers like GitHub also send delta-compressed objects to save
bandwidth:

- **`OBJ_OFS_DELTA` (6)** encodes a negative offset back to an earlier entry in the same packfile
  using a special variable-length integer (`back = ((back + 1) << 7) | (b & 0x7F)`).
- **`OBJ_REF_DELTA` (7)** stores a raw 20-byte base object SHA-1 right after the size header.
- Both then have a zlib stream decoding to: `src_size` (varint), `dst_size` (varint), and a list
  of **copy** (`cmd & 0x80`: read optional offset/size bytes, slice from base) and **insert**
  (`0 < cmd < 0x80`: copy next `cmd` literal bytes) instructions.

The reference solution (`reference/app/main.py`) implements both delta types too, so you can
experiment with cloning real repositories after finishing!

## Step by step

1. Implement `pkt_line()` and `parse_pkt_lines()`.
2. Implement `discover_refs(url)` with `urllib.request.urlopen`.
3. Implement `fetch_packfile(url, head_sha)` sending `want <sha>\n`, `0000`, `done\n`.
4. Implement `unpack_packfile(pack, git_dir)`:
   - Verify `PACK`, version `2`, and trailing 20-byte SHA-1 checksum.
   - Loop `count` times, reading type + varint size, decompressing with `zlib.decompressobj()`,
     and calling `write_object(obj_type, content, git_dir)`.
5. Write `refs/heads/<branch>` and `HEAD`.
6. Read the `HEAD` commit object, extract the `tree <sha>` from its first line, and recursively
   check out the tree into `<dir>/`.

## Try it yourself

You can test your clone directly with:

```bash
python tester.py
```

And inspect the cloned repo using your earlier commands:

```bash
cd <cloned-dir>
python -m app.main cat-file -p <head-sha>
```

## Run the tests

```bash
python tester.py --all
```

## Mentor notes

- **Remember `zlib.decompressobj()`** — calling `zlib.decompress()` works only on the *first* object if there are trailing bytes, or silently drops the offset you need for object #2.
- **Keep your working tree checkout clean** — create parent directories before writing nested files, and remember `dest.chmod(0o755)` on POSIX when a tree entry's mode is `"100755"`.
- **Checksum check first** — verifying `hashlib.sha1(pack[:-20]).digest() == pack[-20:]` catches truncated HTTP reads immediately instead of giving confusing zlib errors.

## Common mistakes

- **Forgetting the object header before hashing** — SHA-1 must cover `b"<type> <len>\x00" + content`, not just raw content.
- **Not decompressing with `zlib`** — loose objects in `.git/objects/` are zlib-compressed on disk.
