---
order: 9
id: inspect-request-bodies
title: Inspect request bodies
difficulty: medium
extension: base
estimate: 35
concepts:
  - JSON inspection
  - form-urlencoded
  - body size limits
  - binary safety
test: test_09_inspect_request_bodies.py
hints:
  - Cap request body reading at `MAX_BODY_BYTES = 1024 * 1024` (1 MiB) and return `413 Payload Too
    Large` if exceeded.
  - For `application/json`, parse with `json.loads` (which automatically decodes `\u003c` unicode
    escapes!) and recursively collect all keys and string values.
  - Skip text scoring for binary `Content-Type` headers (`image/*`, `audio/*`, `video/*`,
    `application/octet-stream`, `application/pdf`) while still forwarding the exact bytes.
ref_files:
  - app/main.py
check:
  question: Why must a WAF enforce a maximum inspectable body size?
  options:
    - GET requests always have large bodies
    - Unbounded buffering lets attackers exhaust proxy memory with a single giant POST upload (OOM
      DoS)
    - Python sockets cap reads at 1 KiB
  answer: 1
  explanation: Bounding body inspection protects proxy availability while still covering typical JSON
    and form attack payloads.
---

Inspecting only URLs stops half the attacks. Modern APIs carry user input inside `POST`, `PUT`,
and `PATCH` request bodies — often nested deep inside JSON objects or disguised with unicode
escapes like `\u003cscript\u003e`.

## Your task

Read and inspect incoming request bodies (up to **1 MiB**; return `413 Payload Too Large` if
larger) based on `Content-Type`:

- **`application/json`** (or `*+json`): parse JSON recursively and extract every key and scalar
  value for normalization, anomaly scoring, and ML scoring. If JSON is invalid, fall back to
  inspecting the raw decoded text.
- **`application/x-www-form-urlencoded`**: parse with `urllib.parse.parse_qsl` and inspect
  decoded keys and values.
- **Text types** (`text/*` or unknown): inspect the UTF-8 decoded body text.
- **Binary types** (`image/*`, `audio/*`, `video/*`, `application/octet-stream`,
  `application/pdf`): **skip** text scoring to avoid false positives on random bytes, and
  forward the body untouched.

Always forward the **exact original body bytes** to upstream when a request is allowed.

## Why recursive JSON parsing beats raw regex

In raw JSON, `<script>` can be written as `\u003cscript\u003e`. A regex running over raw bytes
misses it completely. Calling `json.loads()` decodes unicode escapes first — then your
normalizer and scorers inspect the exact string the backend app will receive.

## Run the tests

```bash
python tester.py
```

## Try it yourself

Run this stage's automated test directly, then verify all prior stages still pass:

```bash
python tester.py --only 9
python tester.py 9
```

Use `python tester.py -v 9` if you want the full pytest assertion diff.

## Common mistakes

- **Reading an unbounded `Content-Length` into memory** — enforce the maximum body size limit and return `413 Payload Too Large` before allocating oversized buffers.
- **Trying to parse binary uploads as JSON or UTF-8** — inspect `Content-Type` and skip structured text inspection safely on binary payloads instead of throwing `UnicodeDecodeError`.
- **Inspecting only top-level JSON keys** — recursively walk nested dicts and lists so payloads hidden inside deep objects or arrays are still scored.
