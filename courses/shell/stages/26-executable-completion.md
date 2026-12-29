---
order: 26
id: executable-completion
title: Executable completion
difficulty: medium
extension: completions
estimate: 20
concepts:
  - PATH
  - tab-completion
  - executables
test: test_26_executable_completion.py
hints:
  - Always handle non-existent directories in `PATH` by skipping them cleanly.
  - Remember to filter out non-executable files and subdirectories.
ref_files:
  - app/main.py
---

Builtins are just a tiny fraction of the commands users run. Extend command completion to scan every directory in `PATH` for executable files.

## Your task

Include executable regular files from `PATH` directories in command completion candidates.

## What you need to know

Reuse the same `os.path.isfile(full) and os.access(full, os.X_OK)` check from `type`. Deduplicate names with a `set` in case two `PATH` directories contain the same command name, and guard `os.listdir` with `try/except OSError` for missing directories.

## Step by step

1. Write `list_path_executables(prefix)` scanning `os.environ.get("PATH", "").split(os.pathsep)`.
2. Union the result with matching `BUILTINS` and sort.
3. Return unique match with trailing space.

## Try it yourself

```bash
python -m app.main
$ custom_ex<TAB>
```

## Run the tests

```bash
python tester.py 26
```

## Common mistakes

- **Forgetting to flush after writing completion text** — raw terminal output and bell bytes (`\x07`) stall unless flushed immediately.
- **Completing builtins and forgetting `PATH` executables (or vice versa)** — deduplicate matches across builtins and executable files in `PATH`.
- **Crashing on unreadable directories in `PATH`** — skip missing or permission-denied entries when scanning executables.
