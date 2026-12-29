---
order: 120
id: the-passwords-property
title: The passwords property
difficulty: easy
extension: authentication
estimate: 10
concepts:
  - passwords property
test: test_120_the_passwords_property.py
hints:
  - Return `list(user.passwords)` so callers cannot mutate internal state.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_120_the_passwords_property.py` and re-run `python tester.py --only 120 -v` to
    inspect any mismatch.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `authentication` — builds on the base server.

Include `"passwords"` initialized to an empty list `[]` in `ACL GETUSER default`.

## What you need to know

Passwords are always stored as lowercase SHA-256 hex digests, never plaintext.

## Wire format example

```text
passwords -> []
```

## Step by step

1. Parse the command and arguments for **The passwords property** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Gate unauthenticated sockets strictly before command execution (allowing only `AUTH`/permitted commands) and keep user flags/password checks consistent.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 120`.
4. Confirm your implementation covers these test cases: `acl passwords property`.
5. Run `python tester.py 120` to confirm every earlier base and `authentication` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 120
```

## Common mistakes

- Returning `None` instead of an empty RESP array `*0\r\n`.
