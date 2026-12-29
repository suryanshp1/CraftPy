---
order: 10
id: the-cd-builtin-absolute-paths
title: "The cd builtin: Absolute paths"
difficulty: medium
extension: navigation
estimate: 15
concepts:
  - cd
  - os.chdir
  - absolute-paths
test: test_10_the_cd_builtin_absolute_paths.py
hints:
  - "Use `try: os.chdir(target) except OSError:`."
  - "Match the exact error message: `cd: <path>: No such file or directory`."
  - |-
    ```python
    try:
        os.chdir(target)
    except OSError:
        print(f"cd: {target}: No such file or directory", file=sys.stderr)
    ```
ref_files:
  - app/main.py
---

`cd` **must** be a shell builtin because a child process cannot change its parent's working directory.

## Your task

Add `cd` to `BUILTINS` and support absolute paths (`cd /some/dir`). If the path does not exist, print `cd: <path>: No such file or directory`.

## What you need to know

Calling `os.chdir(target)` changes the working directory of the Python shell process itself. Catch `OSError` (covers missing directories, files treated as directories, and permission errors).

## Step by step

1. Add `"cd"` to `BUILTINS`.
2. Handle `elif cmd == "cd":` and call `os.chdir(args[0])`.
3. On `OSError`, print `f"cd: {target}: No such file or directory"`.

## Try it yourself

```bash
python -m app.main
$ cd /tmp
$ pwd
```

## Run the tests

```bash
python tester.py 10
```

## Common mistakes

- **Passing a literal `~` to `os.chdir()`** — expand leading `~` via `os.environ.get("HOME")` before changing directories.
- **Crashing on missing directories** — catch `FileNotFoundError` / `NotADirectoryError` and print `cd: <path>: No such file or directory`.
- **Caching `os.getcwd()` wrongly** — query `os.getcwd()` dynamically so `pwd` always reflects the real process working directory.
