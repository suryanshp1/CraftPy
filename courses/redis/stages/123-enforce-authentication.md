---
order: 123
id: enforce-authentication
title: Enforce authentication
difficulty: medium
extension: authentication
estimate: 20
concepts:
  - NOAUTH
  - enforcement
test: test_123_enforce_authentication.py
hints:
  - Check `if not client.authed:` before Pub/Sub, transactions, or normal command dispatch.
  - Double-check the exact CRLF (`\r\n`) wire bytes expected by
    `tests/test_123_enforce_authentication.py` and re-run `python tester.py --only 123 -v` to
    inspect any mismatch.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `authentication` — builds on the base server.

Require authentication on new connections whenever the `default` user no longer has `nopass`.

## What you need to know

Initialize `client.authed = not self.store.default_requires_auth()` when accepting a socket. Reject every command except `AUTH` and `QUIT` with `-NOAUTH Authentication required.` while unauthenticated.

## Wire format example

```text
Unauthenticated client PING -> -NOAUTH Authentication required.
```

## Step by step

1. Parse the command and arguments for **Enforce authentication** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Gate unauthenticated sockets strictly before command execution (allowing only `AUTH`/permitted commands) and keep user flags/password checks consistent.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 123`.
4. Confirm your implementation covers these test cases: `enforce auth`.
5. Run `python tester.py 123` to confirm every earlier base and `authentication` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 123
```

## Common mistakes

- Locking out the `AUTH` command itself makes it impossible to sign in!
- Forgetting to block `ACL WHOAMI` before auth.
