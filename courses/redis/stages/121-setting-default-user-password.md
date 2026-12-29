---
order: 121
id: setting-default-user-password
title: Setting default user password
difficulty: medium
extension: authentication
estimate: 20
concepts:
  - ACL SETUSER
  - SHA-256
test: test_121_setting_default_user_password.py
hints:
  - Strip the leading `>` before hashing.
  - Also handle `nopass` and `resetpass` rules cleanly.
ref_files:
  - app/store.py
  - app/main.py
---

> **Extension:** `authentication` — builds on the base server.

Implement `ACL SETUSER <user> >password` hashing the password with SHA-256 and clearing `nopass`.

## What you need to know

In Redis ACL syntax, a `>` prefix adds a password. Store `hashlib.sha256(pw.encode()).hexdigest()` and set `user.nopass = False`.

## Wire format example

```text
ACL SETUSER default >secret -> +OK\r\n
```

## Step by step

1. Parse the command and arguments for **Setting default user password** in `app/resp.py` and dispatch it to `app/store.py` from `app/main.py`.
2. Gate unauthenticated sockets strictly before command execution (allowing only `AUTH`/permitted commands) and keep user flags/password checks consistent.
3. Update `app/store.py` so state mutations, edge cases, and error replies match Redis semantics — then run `python tester.py --only 121`.
4. Confirm your implementation covers these test cases: `acl setuser password`.
5. Run `python tester.py 121` to confirm every earlier base and `authentication` stage stays green.

## Try it yourself

Start your server:

```bash
python -m app.main
```

And run this stage's test suite:

```bash
python tester.py --only 121
```

## Common mistakes

- Hashing the leading `>` character along with the password!
- Storing plaintext passwords instead of SHA-256 hex digests.
