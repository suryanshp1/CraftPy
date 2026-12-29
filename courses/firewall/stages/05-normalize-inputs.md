---
order: 5
id: normalize-inputs
title: Normalize request inputs
difficulty: medium
extension: base
estimate: 35
concepts:
  - canonicalization
  - double URL encoding
  - HTML entities
  - null bytes
test: test_05_normalize_inputs.py
hints:
  - Run `urllib.parse.unquote_plus` and `html.unescape` inside a loop (up to 5 passes) until the
    string stops changing.
  - Remove null bytes (`\x00`), replace backslashes (`\`) with `/`, collapse repeated whitespace,
    and lowercase.
  - For URL paths, use `posixpath.normpath` after decoding and replacing `\` so `/public/../admin`
    collapses to `/admin`.
ref_files:
  - app/main.py
check:
  question: Why do WAFs cap iterative URL/entity decoding loops (e.g., at 5 passes) instead of looping
    blindly?
  options:
    - Attackers never encode payloads more than once
    - To defeat multi-layer evasion while bounding CPU cost against crafted decoding-bomb inputs
    - RFC 3986 bans percent signs after 5 bytes
  answer: 1
  explanation: Capping decode depth stops double/triple-encoding bypasses without exposing the proxy
    to denial-of-service loops.
---

Naive firewalls check raw strings — and attackers bypass them in five seconds with encoding
tricks. Here are classic evasions against a blocklist containing `/admin` and `badword`:

- **Double URL encoding**: `/%2561dmin` → decodes once to `/%61dmin` → twice to `/admin`.
- **Path traversal**: `/public/../admin` or `/public/..\admin` → resolves to `/admin`.
- **HTML entity encoding**: `%26%23x62%3Badword` → `&#x62;adword` → `badword`.
- **Null-byte splitting**: `/adm%00in` or `bad%00word` → strips `\x00` → `/admin`, `badword`.
- **Mixed case & extra whitespace**: `BaDwOrD` or `union   select`.

## Your task

Write two normalization helpers and inspect **only** the normalized copies while keeping the
original request untouched for benign forwarding:

1. `normalize_path(raw_path)` — iteratively decode percent-encoding (`urllib.parse.unquote`)
   and HTML entities, strip `\x00`, convert `\` to `/`, run `posixpath.normpath`, and
   lowercase.
2. `normalize_text(raw)` — iteratively decode (`urllib.parse.unquote_plus` + `html.unescape`,
   capped at 5 passes), strip `\x00`, convert `\` to `/`, collapse whitespace, and lowercase.

Apply them before checking `blocked_paths` and `blocked_patterns`.

## Why cap the decode loop at 5 passes?

Iterating until stable catches double and triple encoding, while capping at 5 passes bounds CPU
work so an attacker cannot trigger excessive looping with deeply nested `%252525...` payloads.

## Step by step

1. Implement `normalize_text(raw, max_passes=5)`.
2. Implement `normalize_path(raw_path)` using `unquote` (not `unquote_plus`, so literal `+` in
   paths stays intact) and `posixpath.normpath`.
3. Normalize `blocked_paths` and `blocked_patterns` when loading `rules.json`.
4. Match rules against the normalized path and query string.

## Try it yourself

```bash
curl -i "http://127.0.0.1:8080/%2561dmin"
curl -i --path-as-is "http://127.0.0.1:8080/public/../admin"
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Decoding URL encoding only once** — attackers bypass single-pass checks with `%252e%252e%252f`; loop `urllib.parse.unquote` until the value stabilizes (with a max pass cap).
- **Skipping HTML entity or null-byte cleanup** — unescape HTML entities, normalize path separators/case, and strip `\x00` before matching signatures.
- **Mutating the request sent upstream** — inspect the normalized copy while preserving the raw HTTP semantics expected by legitimate backend routes.
