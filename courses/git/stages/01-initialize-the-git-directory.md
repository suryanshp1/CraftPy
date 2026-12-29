---
order: 1
id: initialize-the-git-directory
title: Initialize the .git directory
difficulty: very_easy
extension: base
estimate: 15
concepts:
- repository layout
- HEAD
- CLI arguments
test: test_01_init.py
hints:
- Read the subcommand from `sys.argv[1]`. When it is `"init"`, create `.git`, `.git/objects`, and `.git/refs`.
- 'Write `ref: refs/heads/main\n` to `.git/HEAD` so Git knows which branch is checked out.'
- "```python\nimport os\nimport sys\n\ncommand = sys.argv[1]\nif command == \"init\":\n    os.makedirs(\"\
  .git/objects\", exist_ok=True)\n    os.makedirs(\".git/refs\", exist_ok=True)\n    with open(\".git/HEAD\"\
  , \"w\", encoding=\"ascii\") as f:\n        f.write(\"ref: refs/heads/main\\n\")\n    print(\"Initialized\
  \ git directory\")\n```"
ref_files:
- app/main.py
check:
  question: What exact path layout does Git use inside `.git/objects/`?
  options:
  - '`.git/objects/<full-sha1>`'
  - '`.git/objects/<first-2-hex>/<remaining-38-hex>`'
  - '`.git/objects/<branch>/<filename>`'
  answer: 1
  explanation: Splitting the first 2 hex chars into a subdirectory prevents dumping tens of thousands
    of loose object files into a single folder.
---

Every Git repository is just an ordinary folder with a hidden `.git/` directory inside it.
Before you can store files, trees, or commits, your program needs to create that skeleton.

## Your task

Implement the `init` command so that running:

```bash
python -m app.main init
```

creates:

- `.git/`
- `.git/objects/`
- `.git/refs/`
- `.git/HEAD` containing `ref: refs/heads/main\n`

and prints `Initialized git directory` (or any helpful message) and exits with code `0`.

## What you need to know

A brand-new repository only needs three things to be valid:

- **`.git/objects/`** — Git's content-addressable database. Every blob, tree, and commit lives here.
- **`.git/refs/`** — human-readable pointers (branches and tags) that store 40-character commit hashes.
- **`.git/HEAD`** — tells Git what branch you are currently on. It is a plain text file containing:

  ```
  ref: refs/heads/main
  ```

Notice that `refs/heads/main` does not exist yet! Git only creates that file when you make your first commit.

## Step by step

1. Open `app/main.py` and inspect the commented Stage 1 snippet.
2. Read the command name from `sys.argv[1]`.
3. When `command == "init"`, create `.git/objects` and `.git/refs` (use `os.makedirs(..., exist_ok=True)` so re-running is safe).
4. Write `"ref: refs/heads/main\n"` to `.git/HEAD`.
5. Print `"Initialized git directory"`.

## Try it yourself

Run it in a temporary folder so you don't pollute your project directory:

```bash
mkdir /tmp/my-repo && cd /tmp/my-repo
python -m app.main init
ls -la .git
cat .git/HEAD
```

You should see `objects/`, `refs/`, and `HEAD` pointing at `refs/heads/main`.

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Forgetting the trailing newline in `.git/HEAD`** — write `"ref: refs/heads/main\n"`, not `"ref: refs/heads/main"`.
- **Printing debug text to stdout** — starting in Stage 2, tests check stdout byte-for-byte. Keep debug prints on `file=sys.stderr` (like the starter file already does).
- **Calling `git init` via `subprocess`** — build `.git/` directly with Python's `os` / `pathlib`.
