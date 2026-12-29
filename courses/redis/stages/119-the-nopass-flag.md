---
order: 119
id: the-nopass-flag
title: The nopass flag
difficulty: easy
extension: authentication
estimate: 10
concepts:
  - nopass flag
test: test_119_the_nopass_flag.py
hints:
  - Start `default` with `nopass=True` and include `"nopass"` in `flags` while true.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by `tests/test_119_the_nopass_flag.py`
    and re-run `python tester.py --only 119 -v` to inspect any mismatch.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `authentication` — builds on the base server.

Include the `"nopass"` flag on the default user until a password is configured.

## What you need to know

A user with `nopass` allows connections without requiring `AUTH`.

## Wire format example

```text
flags -> ["on", "nopass"]
```

## Step by step

1. Parse the command and arguments for **The nopass flag** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Gate unauthenticated sockets strictly before command execution (allowing only `AUTH`/permitted commands) and keep user flags/password checks consistent.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 119`.
4. Confirm your implementation covers these test cases: `acl nopass flag`.
5. Run `python tester.py 119` to confirm every earlier base and `authentication` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 119
```

## Common mistakes

- Omitting `"nopass"` from initial `flags`.
