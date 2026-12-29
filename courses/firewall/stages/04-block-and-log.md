---
order: 4
id: block-and-log
title: Block and log
difficulty: easy
extension: base
estimate: 25
concepts:
  - blocklists
  - JSONL audit logs
  - request IDs
test: test_04_block_and_log.py
hints:
  - Load `--rules` with `json.load` if provided; default `blocked_paths` and `blocked_patterns` to
    empty lists.
  - Generate a short unique `request_id = uuid.uuid4().hex[:12]` for every request and include it in
    both the `X-Request-ID` header and the audit log entry.
  - Wrap file appends in a `threading.Lock()` so concurrent requests never interleave partial JSON
    lines.
ref_files:
  - app/main.py
check:
  question: Why write WAF block events as JSONL (one JSON object per line) instead of rewriting a
    single JSON array file?
  options:
    - JSON arrays cannot hold timestamps
    - Appending one line is atomic-friendly, O(1), and stream-readable without parsing the entire
      log file on every block
    - Python lacks `json.dumps` for lists
  answer: 1
  explanation: JSONL lets high-throughput proxies append audit records safely and lets SIEM tools tail
    logs line by line.
---

A reverse proxy becomes a **firewall** the moment it can say *no* — and leave a reliable paper
trail for incident responders.

## Your task

Support two new CLI flags:

- `--rules <rules.json>`: optional JSON config with:
  ```json
  {
    "blocked_paths": ["/admin", "/.env"],
    "blocked_patterns": ["forbidden_token"]
  }
  ```
- `--log <audit.jsonl>`: optional path to a JSON Lines audit log file.

When a request matches a `blocked_paths` entry (exact path or sub-path like `/admin/settings`)
or contains a `blocked_patterns` substring (case-insensitive) in the path or query:

1. **Do not** forward the request to upstream.
2. Return `403 Forbidden` with header `X-Request-ID: <id>` and JSON body:
   ```json
   {"error": "blocked", "reason": "blocked_path:/admin", "request_id": "<id>"}
   ```
3. Append one JSON object per line to `--log` containing at least:
   `timestamp`, `request_id`, `action` (`"block"` or `"allow"`), `method`, `path`,
   `client_ip`, `reason`, and `status`.

## Why JSONL instead of a JSON array?

An append-only **JSON Lines** file (`audit.jsonl`) survives crashes without corrupting earlier
records, streams cleanly into `jq`, Splunk, or Loki, and takes constant time per write under a
lock.

## Step by step

1. Parse `--rules` and `--log` in `main()`.
2. Write a small `AuditLogger` class with a `threading.Lock()` that appends
   `json.dumps(entry, sort_keys=True) + "\n"`.
3. Check `blocked_paths` using segment boundaries (`path == b or path.startswith(b + "/")`) so
   blocking `/admin` doesn't accidentally block `/administrator-guide`.
4. Return `403` with `X-Request-ID` when blocked, and record every decision to `--log`.

## Try it yourself

```bash
echo '{"blocked_paths": ["/admin"], "blocked_patterns": ["secret"]}' > rules.json
python -m app.main --listen 8080 --upstream http://127.0.0.1:9000 --rules rules.json --log audit.jsonl
curl -i http://127.0.0.1:8080/admin/users
cat audit.jsonl
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Buffering audit logs without flushing** — flush each JSONL line after writing so tests and log shippers observe blocked events immediately.
- **Missing or inconsistent request IDs** — return the same request ID in both the `403` JSON response/header and the JSONL audit entry so incidents correlate cleanly.
- **Forwarding blocked requests anyway** — return immediately after sending `403` and logging the event so blocked payloads never reach the upstream server.
