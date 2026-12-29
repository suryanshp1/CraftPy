---
order: 11
id: the-cd-builtin-relative-paths
title: "The cd builtin: Relative paths"
difficulty: medium
extension: navigation
estimate: 10
concepts:
  - cd
  - relative-paths
test: test_11_the_cd_builtin_relative_paths.py
hints:
  - You do not need manual string concatenation — `os.chdir("../foo")` works directly.
  - Print the original `target` string in the error message if `os.chdir` fails.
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

Users rarely type full paths. `cd` should resolve relative paths like `sub`, `./sub`, `..`, and `../other` against the current working directory.

## Your task

Ensure `cd` works cleanly with relative paths (`./dir`, `../sibling`, `..`).

## What you need to know

`os.chdir()` delegates path resolution directly to the OS kernel, which resolves `.`, `..`, and relative segments against the process's cwd automatically.

## Step by step

1. Verify `cd` passes the relative argument straight to `os.chdir()`.
2. Test navigating into a child directory, up with `..`, and into a sibling with `../other`.

## Try it yourself

```bash
python -m app.main
$ cd ./sub
$ pwd
$ cd ..
$ pwd
```

## Run the tests

```bash
python tester.py 11
```

## Common mistakes

- **Passing a literal `~` to `os.chdir()`** — expand leading `~` via `os.environ.get("HOME")` before changing directories.
- **Crashing on missing directories** — catch `FileNotFoundError` / `NotADirectoryError` and print `cd: <path>: No such file or directory`.
- **Caching `os.getcwd()` wrongly** — query `os.getcwd()` dynamically so `pwd` always reflects the real process working directory.
