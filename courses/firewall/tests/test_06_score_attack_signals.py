"""Stage 6 — Score attack signals: additive anomaly scoring across OWASP categories."""

from fw_helpers import MockUpstream, firewall, http_request, read_audit_log
from harness import check, expect_eq


def test_scores_sqli_xss_lfi_cmdi_and_allows_benign(tmp_path):
    log_file = tmp_path / "audit.jsonl"
    attacks = [
        ("SQLi UNION SELECT", "/api/users?q=1+union+all+select+username,password+from+users"),
        ("SQLi tautology", "/api/login?user=admin%27%20or%20%271%27=%271"),
        ("XSS script tag", "/api/comment?text=%3Cscript%3Ealert(1)%3C/script%3E"),
        ("XSS double-encoded", "/api/comment?text=%26lt%3Bscript%26gt%3Balert(1)%26lt%3B/script%26gt%3B"),
        ("Path traversal /etc/passwd", "/api/file?name=../../../../etc/passwd"),
        ("Command injection", "/api/ping?host=127.0.0.1;cat%20/etc/passwd"),
    ]
    benign = [
        "/api/search?q=python+programming",
        "/products/42?sort=price&order=asc",
        "/blog/getting-started-with-firewalls",
        "/api/users?name=alice%20smith",
    ]

    with MockUpstream() as upstream:
        with firewall(upstream.url, log_path=log_file, threshold=5) as (port, prog):
            for label, path in attacks:
                status, _, _ = http_request(port, "GET", path, logs=prog.logs)
                expect_eq(status, 403, f"attack ({label}) should be blocked", prog.logs())

            for path in benign:
                status, _, _ = http_request(port, "GET", path, logs=prog.logs)
                expect_eq(status, 200, f"benign ({path}) should be allowed", prog.logs())

            expect_eq(upstream.request_count, len(benign), "only benign requests should reach upstream", prog.logs())

            entries = read_audit_log(log_file, prog.logs)
            blocked = [e for e in entries if e.get("action") == "block"]
            check(len(blocked) == len(attacks), f"Expected {len(attacks)} blocked log entries, got {len(blocked)}", prog.logs())
            for e in blocked:
                check(isinstance(e.get("score"), int) and e["score"] >= 5, f"Expected score >= 5 in {e!r}", prog.logs())
                check(isinstance(e.get("rules"), list) and len(e["rules"]) > 0, f"Expected matched rules in {e!r}", prog.logs())
