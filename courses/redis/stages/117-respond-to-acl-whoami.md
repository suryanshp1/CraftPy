---
order: 117
id: respond-to-acl-whoami
title: Respond to ACL WHOAMI
difficulty: easy
extension: authentication
estimate: 15
concepts:
  - ACL WHOAMI
test: test_117_respond_to_acl_whoami.py
hints:
  - Match subcommand `args[1].upper() == b"WHOAMI"`.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_117_respond_to_acl_whoami.py` and re-run `python tester.py --only 117 -v` to inspect
    any mismatch.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `authentication` — builds on the base server.

Implement `ACL WHOAMI` returning the authenticated username (`"default"`) as a bulk string.

## What you need to know

Every connection tracks `client.username`, initialized to `"default"`.

## Wire format example

```text
ACL WHOAMI -> "default"
```

## Step by step

1. Parse the command and arguments for **Respond to ACL WHOAMI** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Gate unauthenticated sockets strictly before command execution (allowing only `AUTH`/permitted commands) and keep user flags/password checks consistent.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 117`.
4. Confirm your implementation covers these test cases: `acl whoami`.
5. Run `python tester.py 117` to confirm every earlier base and `authentication` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 117
```

## Common mistakes

- Returning a simple string instead of a bulk string.
