---
order: 12
id: the-cd-builtin-home-directory
title: "The cd builtin: Home directory"
difficulty: medium
extension: navigation
estimate: 10
concepts:
  - cd
  - HOME
  - tilde
test: test_12_the_cd_builtin_home_directory.py
hints:
  - Always read `os.environ.get("HOME", "")` at runtime so tests overriding `HOME` work.
  - Remember to handle `cd` with no arguments as well as `cd ~` and `cd ~/sub`.
  - |-
    ```python
    target = args[0] if args else os.environ.get("HOME", "")
    if target == "~":
        target = os.environ.get("HOME", "")
    elif target.startswith("~/"):
        target = os.path.join(os.environ.get("HOME", ""), target[2:])
    ```
ref_files:
  - app/main.py
---

Typing `cd ~` (or just `cd`) jumps straight to the user's home directory, stored in the `HOME` environment variable.

## Your task

Expand `~` and `~/...` (and bare `cd` with no arguments) to `os.environ.get("HOME", "")`.

## What you need to know

The OS kernel does not know about `~` — expanding `~` is the shell's job! Replace `target == "~"` (or empty args) with `HOME`, and `target.startswith("~/")` with `os.path.join(HOME, target[2:])`.

## Step by step

1. If `args` is empty, set `target = os.environ.get("HOME", "")`.
2. If `target == "~"`, replace with `HOME`.
3. If `target.startswith("~/")`, join `HOME` with `target[2:]`.

## Try it yourself

```bash
python -m app.main
$ cd ~
$ pwd
```

## Run the tests

```bash
python tester.py 12
```

## Common mistakes

- **Passing a literal `~` to `os.chdir()`** — expand leading `~` via `os.environ.get("HOME")` before changing directories.
- **Crashing on missing directories** — catch `FileNotFoundError` / `NotADirectoryError` and print `cd: <path>: No such file or directory`.
- **Caching `os.getcwd()` wrongly** — query `os.getcwd()` dynamically so `pwd` always reflects the real process working directory.
