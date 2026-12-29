---
order: 5
id: write-tree
title: Write a tree object
difficulty: medium
extension: base
estimate: 40
concepts:
  - recursion
  - canonical sorting
  - file modes
test: test_05_write_tree.py
hints:
  - 'Skip the `.git` directory when walking the current folder (`if entry.name == ".git":
    continue`).'
  - For directories, use mode `"40000"` (no leading zero). For files, use `"100755"` if executable
    (`st.st_mode & 0o111` on POSIX), otherwise `"100644"`.
  - Git sorts directories **as if their name ended with `/`**! So `alpha-notes.txt` comes *before*
    `alpha/` because `ord('-')` (45) < `ord('/')` (47).
  - |-
    ```python
    items.sort(key=lambda item: (item[1] + "/" if item[0] == "40000" else item[1]).encode("utf-8"))
    payload = bytearray()
    for mode, name, sha in items:
        payload.extend(f"{mode} {name}\0".encode("utf-8"))
        payload.extend(bytes.fromhex(sha))
    tree_sha = write_object("tree", bytes(payload))
    ```
ref_files:
  - app/main.py
check:
  question: Why does Git sort tree entries canonically before hashing a tree object?
  options:
    - To display folders alphabetically in terminals
    - So identical directory contents always yield the exact same tree SHA-1 regardless of
      filesystem enumeration order
    - Because zlib requires sorted input bytes
  answer: 1
  explanation: Deterministic ordering guarantees content-addressability across Linux, macOS, and
    Windows filesystems.
---

Now you'll snapshot an entire directory tree — including nested subdirectories and file
permissions — into Git's object store.

## Your task

Implement `write-tree`:

```bash
python -m app.main write-tree
```

Recursively scan the current working directory (ignoring `.git`), write blob objects for every
file and tree objects for every non-empty subdirectory, write the root tree object, and print
its 40-character SHA-1 hash.

## What you need to know

A valid Git tree MUST be **deterministic** — the same directory on two different machines must
produce the exact same SHA-1 hash. Two rules guarantee that:

1. **Canonical sorting** — entries are sorted by raw UTF-8 bytes, and **directories sort as if
   they had a trailing `/`**.
   - Example: `alpha-notes.txt` vs directory `alpha`
   - Naive sort compares `"alpha"` < `"alpha-notes.txt"` (wrong!).
   - Git compares `"alpha/"` vs `"alpha-notes.txt"`. Because ASCII `'-'` (45) < `'/'` (47),
     `alpha-notes.txt` comes **first**.
2. **File modes** —
   - Regular file: `100644`
   - Executable file (POSIX execute bit set, `st_mode & 0o111`): `100755`
   - Symlink (optional): `120000`
   - Directory: `40000` (5 characters, NO leading zero)
3. **Empty directories** — Git does not track empty directories; skip subdirectories that have
   no entries.
4. **Ignore `.git`** — never snapshot the repository database inside itself!

## Step by step

1. Write a recursive function `write_tree(directory: Path) -> str`.
2. Iterate with `os.scandir(directory)`, skipping `.git`.
3. For a regular file, read its bytes, call `write_object("blob", data)`, and detect `100755` vs `100644`.
4. For a subdirectory, recurse to get `sub_sha`. If the directory wasn't empty, append `("40000", name, sub_sha)`.
5. Sort entries by `(name + "/" if mode == "40000" else name).encode("utf-8")`.
6. Encode each entry as `f"{mode} {name}\0".encode("utf-8") + bytes.fromhex(sha)`.
7. Call `write_object("tree", payload)` and return its SHA-1.

## Try it yourself

```bash
python -m app.main write-tree
python -m app.main ls-tree --name-only <sha-printed-above>
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using `040000` instead of `40000`** — Git omits the leading zero in stored tree objects. Writing `040000` produces the wrong SHA-1.
- **Using `sha.encode()` instead of `bytes.fromhex(sha)`** — you must write 20 raw bytes, not 40 ASCII characters.
- **Sorting only by `name`** — breaks whenever a directory shares a prefix with a hyphenated file like `alpha/` and `alpha-notes.txt`.
