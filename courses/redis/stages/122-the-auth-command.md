---
order: 122
id: the-auth-command
title: The AUTH command
difficulty: medium
extension: authentication
estimate: 20
concepts:
  - AUTH
  - WRONGPASS
test: test_122_the_auth_command.py
hints:
  - Use `hashlib.sha256(pw.encode()).hexdigest() in user.passwords`.
  - Return `SimpleString("OK")` on success.
ref_files:
  - app/main.py
  - app/resp.py
---

> **Extension:** `authentication` — builds on the base server.

Implement `AUTH [username] <password>` verifying SHA-256 password digests.

## What you need to know

Accept both 1-arg (`AUTH <password>`, defaulting username to `"default"`) and 2-arg (`AUTH <username> <password>`) forms. Reject invalid credentials with `-WRONGPASS`.

## Wire format example

```text
AUTH default wrong -> -WRONGPASS invalid username-password pair or user is disabled.
```

## Step by step

1. Parse the command and arguments for **The AUTH command** in `app/resp.py` and dispatch it to `app/main.py` from `app/main.py`.
2. Gate unauthenticated sockets strictly before command execution (allowing only `AUTH`/permitted commands) and keep user flags/password checks consistent.
3. Update `app/main.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 122`.
4. Confirm your implementation covers these test cases: `auth command`.
5. Run `python tester.py 122` to confirm every earlier base and `authentication` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 122
```

## Common mistakes

- Only supporting 2-argument `AUTH` breaks single-argument `AUTH <password>` clients.
