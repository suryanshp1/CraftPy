---
order: 118
id: respond-to-acl-getuser
title: Respond to ACL GETUSER
difficulty: easy
extension: authentication
estimate: 15
concepts:
  - ACL GETUSER
test: test_118_respond_to_acl_getuser.py
hints:
  - Maintain an `ACLUser` dataclass with `name`, `nopass`, and `passwords`.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_118_respond_to_acl_getuser.py` and re-run `python tester.py --only 118 -v` to
    inspect any mismatch.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `authentication` — builds on the base server.

Implement `ACL GETUSER <username>` returning user attributes as an alternating key-value RESP2 array.

## What you need to know

Include `flags` and `passwords` properties. Return `$-1\r\n` if the user does not exist.

## Wire format example

```text
ACL GETUSER default -> ["flags", [...], "passwords", [...]]
```

## Step by step

1. Parse the command and arguments for **Respond to ACL GETUSER** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Gate unauthenticated sockets strictly before command execution (allowing only `AUTH`/permitted commands) and keep user flags/password checks consistent.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 118`.
4. Confirm your implementation covers these test cases: `acl getuser`.
5. Run `python tester.py 118` to confirm every earlier base and `authentication` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 118
```

## Common mistakes

- Returning a flat string instead of nested key-value array.
