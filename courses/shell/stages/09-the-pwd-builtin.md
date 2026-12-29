---
order: 9
id: the-pwd-builtin
title: The pwd builtin
difficulty: easy
extension: navigation
estimate: 10
concepts:
  - pwd
  - getcwd
  - builtins
test: test_09_the_pwd_builtin.py
hints:
  - Don't forget to add `"pwd"` to your `BUILTINS` set so `type pwd` works.
  - Use `os.getcwd()` instead of shelling out to `/bin/pwd`.
  - |-
    ```python
    elif cmd == "pwd":
        print(os.getcwd())
    ```
ref_files:
  - app/main.py
---

Each process has its own **current working directory** (cwd). The `pwd` builtin prints it.

## Your task

Add `pwd` to `BUILTINS` and make it print `os.getcwd()` followed by a newline.

## What you need to know

`os.getcwd()` queries the OS kernel for the shell process's current working directory. Adding `pwd` to `BUILTINS` ensures `type pwd` reports `pwd is a shell builtin`.

## Step by step

1. Add `"pwd"` to `BUILTINS`.
2. Handle `elif cmd == "pwd": print(os.getcwd())`.

## Try it yourself

```bash
python -m app.main
$ pwd
$ type pwd
```

## Run the tests

```bash
python tester.py 9
```

## Common mistakes

- **Passing a literal `~` to `os.chdir()`** — expand leading `~` via `os.environ.get("HOME")` before changing directories.
- **Crashing on missing directories** — catch `FileNotFoundError` / `NotADirectoryError` and print `cd: <path>: No such file or directory`.
- **Caching `os.getcwd()` wrongly** — query `os.getcwd()` dynamically so `pwd` always reflects the real process working directory.
