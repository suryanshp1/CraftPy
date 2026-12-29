---
order: 10
id: prevent-response-leaks
title: Prevent response leaks
difficulty: hard
extension: base
estimate: 40
concepts:
  - DLP
  - secret redaction
  - stack trace suppression
  - safe logging
test: test_10_prevent_response_leaks.py
hints:
  - Only inspect text-like responses (`text/*`, `application/json`, `application/xml`,
    `application/javascript`, etc.) so binary downloads stay intact.
  - Redact matched secrets in place with `[REDACTED]` so JSON bodies remain valid JSON, and
    recompute `Content-Length` after modifying the body.
  - 'Never write leaked secret values into `audit.jsonl` — log only the leak category names (e.g.
    `["aws_access_key"]`) with `"action": "redact"`.'
ref_files:
  - app/main.py
check:
  question: Why redact or block outbound responses containing secrets or stack traces instead of
    returning raw upstream errors?
  options:
    - Internal paths, SQL fragments, and leaked keys give attackers free reconnaissance for
      follow-up exploits
    - Browsers refuse to render HTTP 500 bodies
    - Stack traces invalidate gzip headers
  answer: 0
  explanation: Data-loss prevention (DLP) acts as a final safety net when an application accidentally
    leaks credentials or debug info.
---

Firewalls don't just block bad traffic coming *in* — they also stop sensitive data from
leaking *out* when an application throws an unhandled exception or accidentally serializes a
credential into an API response. This defense is called **Data Loss Prevention (DLP)**.

## Your task

Before returning an upstream response whose `Content-Type` is text-like (`text/*`,
`application/json`, `application/xml`, `application/javascript`, etc.):

1. **Redact leaked secrets in place** (replacing the secret value with `[REDACTED]` so JSON
   stays syntactically valid):
   - AWS Access Key IDs (`AKIA[0-9A-Z]{16}`)
   - PEM private key blocks (`-----BEGIN ... PRIVATE KEY-----` through `-----END ... PRIVATE KEY-----`)
   - API / secret tokens (`sk-...`, `ghp_...`, `api_key=...`, `secret_key=...`, `auth_token=...`)
2. **Suppress stack traces** (Python `Traceback (most recent call last):`, JS/Node
   `at fn (file:line:col)`, Java `Exception in thread "..."`):
   - Replace the response body with a safe generic message:
     - JSON responses: `{"error": "internal_server_error", "request_id": "<id>"}`
     - Other text responses: `Internal Server Error (request_id: <id>)`
   - Ensure status is at least `500` and no file paths or trace lines remain.
3. **Update `Content-Length`** to match the new sanitized body length.
4. **Log redactions safely**: write `"action": "redact"` and `"leaks": [...]` to `audit.jsonl`
   — **never** write the leaked secret value itself into the log file.

## Why audit log hygiene matters

Teams often copy raw responses into centralized logs for debugging — turning a single secret
leak into a permanent breach inside your SIEM. Log *what kind* of leak happened and the
`request_id`, never the secret itself.

## Run the tests

```bash
python tester.py
```

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 10
python tester.py 10
```

Use `python tester.py -v 10` if you want the full pytest assertion diff.

## Common mistakes

- **Scanning only requests and trusting upstream responses** — inspect outgoing bodies and headers for leaked secrets, API keys, and stack traces before returning them to the client.
- **Forgetting to update `Content-Length` after redaction** — replacing a secret changes the response byte length, which breaks HTTP/1.1 framing if the old header is reused.
- **Logging raw matched secrets to the audit log** — log the rule/pattern name and request ID, never the plaintext credential that triggered DLP.
