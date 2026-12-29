---
order: 23
id: builtin-completion
title: Builtin completion
difficulty: medium
extension: completions
estimate: 30
concepts:
  - termios
  - raw-mode
  - tab-completion
test: test_23_builtin_completion.py
hints:
  - Fall back to `sys.stdin.readline()` when `not sys.stdin.isatty()`.
  - Echo printable characters (`ord(ch) >= 32`) manually since `ECHO` is turned off.
  - Always restore termios settings before exiting `read_line()` so subprocesses get a normal
    terminal.
ref_files:
  - app/main.py
---

By default, your terminal buffers keystrokes until you press Enter. To react to the `TAB` key immediately, you need **raw-mode terminal input** via Python's `termios` module.

## Your task

Switch stdin to raw/cbreak mode when connected to a TTY (no GNU `readline` needed). Pressing `TAB` after a partial builtin name like `ech` completes it to `echo`.

## What you need to know

Disabling `ICANON` and `ECHO` in `termios` delivers each keystroke immediately so you can handle backspace (`\x7f`), `TAB` (`\t`), `Enter` (`\r`), `Ctrl+C` (`\x03`), `Ctrl+D` (`\x04`), and arrow keys directly. Keep `OPOST`/`ONLCR` enabled so `\n` renders as `\r\n`, and **always restore the original termios settings in a `finally:` block** before running child processes.

## Step by step

1. When `sys.stdin.isatty()`, save `termios.tcgetattr(fd)` and disable `ECHO | ICANON | IEXTEN | ISIG` and `IXON | ICRNL`.
2. Read 1 byte at a time with `os.read(fd, 1)`.
3. On `\t`, look up matching builtins; if there is exactly 1 match, write the missing suffix to stdout and append it to your input buffer.
4. Restore `old_attrs` in `finally:`.

## Try it yourself

```bash
python -m app.main
$ ech<TAB>
```

## Run the tests

```bash
python tester.py 23
```

## Common mistakes

- **Forgetting to flush after writing completion text** — raw terminal output and bell bytes (`\x07`) stall unless flushed immediately.
- **Completing builtins and forgetting `PATH` executables (or vice versa)** — deduplicate matches across builtins and executable files in `PATH`.
- **Crashing on unreadable directories in `PATH`** — skip missing or permission-denied entries when scanning executables.
