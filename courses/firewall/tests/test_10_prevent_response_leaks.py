"""Stage 10 — Prevent response leaks: redact secrets and suppress stack traces."""

import json

from fw_helpers import MockUpstream, UpstreamResponse, firewall, http_request, parse_json_body, read_audit_log
from harness import check, expect_eq


def test_redacts_secrets_and_suppresses_stack_traces_without_logging_secrets(tmp_path):
    fake_aws = "AKIA" + "EXAMPLE123456789"
    fake_priv = (
        "-----BEGIN RSA PRIVATE KEY-----\n"
        "MIIEFAKEKEYDATA\n"
        "-----END RSA PRIVATE KEY-----"
    )
    fake_trace = (
        "Traceback (most recent call last):\n"
        '  File "/app/db/queries.py", line 42, in run\n'
        "    cursor.execute(sql)\n"
        "sqlite3.OperationalError: syntax error"
    )

    def handler(req):
        if req.path == "/leak/aws":
            return UpstreamResponse(
                status=200,
                body=json.dumps({"key": fake_aws, "ok": True}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
        if req.path == "/leak/privkey":
            return UpstreamResponse(
                status=200,
                body=f"debug:\n{fake_priv}\n".encode("utf-8"),
                headers={"Content-Type": "text/plain"},
            )
        if req.path == "/leak/trace":
            return UpstreamResponse(
                status=500,
                body=fake_trace.encode("utf-8"),
                headers={"Content-Type": "text/plain"},
            )
        return UpstreamResponse(
            status=200,
            body=json.dumps({"message": "safe response"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )

    log_file = tmp_path / "dlp.jsonl"
    with MockUpstream(handler) as upstream:
        with firewall(upstream.url, log_path=log_file) as (port, prog):
            # AWS key redacted in JSON while preserving valid JSON.
            s1, _, b1 = http_request(port, "GET", "/leak/aws", logs=prog.logs)
            expect_eq(s1, 200, "redacted JSON status", prog.logs())
            check(fake_aws.encode() not in b1, "AWS access key must not appear in response", prog.logs())
            j1 = parse_json_body(b1, prog.logs)
            expect_eq(j1["key"], "[REDACTED]", "redacted AWS key value", prog.logs())
            expect_eq(j1["ok"], True, "non-sensitive JSON field preserved", prog.logs())

            # Private key redacted.
            s2, _, b2 = http_request(port, "GET", "/leak/privkey", logs=prog.logs)
            expect_eq(s2, 200, "redacted private key status", prog.logs())
            check(b"PRIVATE KEY" not in b2 and b"MIIEFAKEKEYDATA" not in b2, "Private key must be redacted", prog.logs())
            check(b"[REDACTED]" in b2, "Expected [REDACTED] marker in response", prog.logs())

            # Stack trace suppressed.
            s3, _, b3 = http_request(port, "GET", "/leak/trace", logs=prog.logs)
            expect_eq(s3, 500, "stack trace response status", prog.logs())
            text3 = b3.decode("utf-8", errors="replace")
            check("Traceback" not in text3 and "/app/db/queries.py" not in text3, "Stack trace internals must be suppressed", prog.logs())
            check("Internal Server Error" in text3 or "internal_server_error" in text3, f"Expected safe error message, got {text3!r}", prog.logs())

            # Safe response untouched.
            s4, _, b4 = http_request(port, "GET", "/safe", logs=prog.logs)
            expect_eq(s4, 200, "safe response status", prog.logs())
            expect_eq(parse_json_body(b4, prog.logs).get("message"), "safe response", "safe body preserved", prog.logs())

            # Audit log records redactions WITHOUT storing leaked secret values.
            entries = read_audit_log(log_file, prog.logs)
            redacted = [e for e in entries if e.get("action") == "redact"]
            check(len(redacted) == 3, f"Expected 3 redact audit entries, got {entries!r}", prog.logs())
            raw_log = log_file.read_text(encoding="utf-8")
            check(fake_aws not in raw_log, "Audit log must NEVER contain leaked AWS key", prog.logs())
            check("MIIEFAKEKEYDATA" not in raw_log, "Audit log must NEVER contain leaked private key", prog.logs())
