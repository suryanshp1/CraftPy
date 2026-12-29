"""Stage 4 — Block and log: enforce rules.json and write structured JSONL audit logs."""

from fw_helpers import MockUpstream, firewall, http_request, parse_json_body, read_audit_log, write_rules
from harness import check, expect_eq


def test_blocks_path_and_pattern_and_writes_jsonl(tmp_path):
    rules_file = write_rules(
        tmp_path / "rules.json",
        {
            "blocked_paths": ["/admin", "/.env"],
            "blocked_patterns": ["forbidden_token"],
        },
    )
    log_file = tmp_path / "audit.jsonl"

    with MockUpstream() as upstream:
        with firewall(upstream.url, rules_path=rules_file, log_path=log_file) as (port, prog):
            # Allowed request reaches upstream.
            s_ok, _, _ = http_request(port, "GET", "/api/public", logs=prog.logs)
            expect_eq(s_ok, 200, "allowed request status", prog.logs())
            expect_eq(upstream.request_count, 1, "upstream count after allowed request", prog.logs())

            # Blocked path does not reach upstream.
            s1, h1, b1 = http_request(port, "GET", "/admin/settings", logs=prog.logs)
            expect_eq(s1, 403, "blocked path status", prog.logs())
            data1 = parse_json_body(b1, prog.logs)
            check(bool(data1.get("request_id")), "Expected request_id in 403 JSON body", prog.logs())
            check(bool(h1.get("x-request-id")), "Expected X-Request-ID header on 403 response", prog.logs())

            # Blocked pattern in query does not reach upstream.
            s2, _, _ = http_request(port, "GET", "/api/search?q=forbidden_token", logs=prog.logs)
            expect_eq(s2, 403, "blocked pattern status", prog.logs())
            expect_eq(upstream.request_count, 1, "blocked requests must never hit upstream", prog.logs())

            entries = read_audit_log(log_file, prog.logs)
            blocked = [e for e in entries if e.get("action") == "block"]
            check(len(blocked) >= 2, f"Expected at least 2 blocked audit entries, got {entries!r}", prog.logs())
            for e in blocked:
                check(e.get("request_id"), f"Audit entry missing request_id: {e!r}", prog.logs())
                check(e.get("method") == "GET", f"Audit entry missing method: {e!r}", prog.logs())
                check(e.get("path"), f"Audit entry missing path: {e!r}", prog.logs())
                check(e.get("reason"), f"Audit entry missing reason: {e!r}", prog.logs())
                check(e.get("timestamp"), f"Audit entry missing timestamp: {e!r}", prog.logs())
