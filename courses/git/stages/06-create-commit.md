---
order: 6
id: create-commit
title: Create a commit
difficulty: medium
extension: base
estimate: 25
concepts:
  - commit graph
  - DAG
  - timestamps
test: test_06_create_commit.py
hints:
  - "A commit is plain UTF-8 text: header lines (`tree`, optional `parent`, `author`, `committer`),
    a blank line (`\\n\\n`), and the message ending with `\\n`."
  - Format timestamps as `<unix_seconds> <±HHMM>`, for example `f"{int(time.time())}
    {time.strftime('%z') or '+0000'}"`.
  - Use `write_object("commit", payload)` — the exact same helper you wrote in Stage 3!
  - |-
    ```python
    lines = [f"tree {tree_sha}"]
    for parent in parents:
        lines.append(f"parent {parent}")
    lines.append(f"author {name} <{email}> {ts} {tz}")
    lines.append(f"committer {name} <{email}> {ts} {tz}")
    lines.append("")
    if not message.endswith("\n"):
        message += "\n"
    payload = ("\n".join(lines) + "\n" + message).encode("utf-8")
    print(write_object("commit", payload))
    ```
ref_files:
  - app/main.py
check:
  question: What happens to a commit’s SHA-1 if you change its commit message or parent commit?
  options:
    - Nothing — SHA-1 depends only on the tree
    - It changes completely, which is why Git history forms a tamper-evident DAG
    - Only the first 2 characters change
  answer: 1
  explanation: A commit object hashes tree, parent(s), author, committer, timestamps, and message
    together into one immutable ID.
---

A tree captures *what* the project looks like at one moment. A **commit** wraps that tree with
metadata — who made the snapshot, when, why, and which commit(s) came before it.

## Your task

Implement `commit-tree`:

```bash
python -m app.main commit-tree <tree_sha> -p <parent_sha> -m "commit message"
```

Also support root commits with no `-p <parent_sha>`:

```bash
python -m app.main commit-tree <tree_sha> -m "initial commit"
```

Store the object as type `commit` in `.git/objects/` and print its 40-character SHA-1 hash.

## What you need to know

A commit object is surprisingly simple — just plain UTF-8 text:

```
tree 4b825dc642cb6eb9a060e54bf8d69288fbee4904
parent 0123456789abcdef0123456789abcdef01234567
author Ada Lovelace <ada@example.com> 1700000000 +0000
committer Ada Lovelace <ada@example.com> 1700000000 +0000

Add greeting message
```

Because each commit points backward to its parent commit SHA-1, Git history is a **DAG**
(directed acyclic graph):

```
[root commit] ◀── [commit 2] ◀── [commit 3]
     │                │              │
   tree A           tree B         tree C
```

And because a commit's SHA-1 covers its tree, its parent hash(es), author, timestamp, and
message, changing *any* past commit silently invalidates every descendant hash. That's what
makes Git history tamper-evident.

## Step by step

1. Parse `<tree_sha>`, zero or more `-p <parent_sha>` flags, and `-m <message>`.
2. Build the header lines:
   - `tree <tree_sha>` (always first!)
   - `parent <parent_sha>` (one line per `-p`; omit for a root commit)
   - `author <name> <<email>> <unix_timestamp> <±HHMM>`
   - `committer <name> <<email>> <unix_timestamp> <±HHMM>`
3. Add a blank line (`\n\n`), followed by `<message>` (ensure a trailing `\n`).
4. Call `write_object("commit", payload)` and print the returned SHA-1.

## Try it yourself

```bash
tree=$(python -m app.main write-tree)
commit=$(python -m app.main commit-tree "$tree" -m "first commit")
python -m app.main cat-file -p "$commit"
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Missing the blank line between headers and message** — without `\n\n`, Git cannot tell where headers end and the commit message begins.
- **Forgetting `parent` when `-p` is passed (or adding an empty `parent ` line for root commits)** — include `parent <sha>` only when `-p` is provided.
- **Invalid timezone format** — Git requires `+HHMM` or `-HHMM` (no colon, e.g. `+0000`, `-0500`).
