"""Stage 5 — Normalize request inputs: defeat URL, HTML-entity, null-byte and traversal evasions."""

from fw_helpers import MockUpstream, firewall, http_request, write_rules
from harness import expect_eq


def test_defeats_common_encoding_and_path_evasions(tmp_path):
    rules_file = write_rules(
        tmp_path / "rules.json",
        {
            "blocked_paths": ["/admin"],
            "blocked_patterns": ["badword"],
        },
    )
    evasion_requests = [
        ("double-url-encoded path", "/%2561dmin"),
        ("path traversal to blocked path", "/public/../admin"),
        ("backslash traversal to blocked path", "/public/..\\admin"),
        ("null-byte split path", "/adm%00in"),
        ("mixed-case pattern", "/api/check?q=BaDwOrD"),
        ("html-entity encoded pattern", "/api/check?q=%26%23x62%3Badword"),
        ("null-byte split pattern", "/api/check?q=bad%00word"),
    ]

    with MockUpstream() as upstream:
        with firewall(upstream.url, rules_path=rules_file) as (port, prog):
            for label, target in evasion_requests:
                status, _, _ = http_request(port, "GET", target, logs=prog.logs)
                expect_eq(status, 403, f"evasion ({label}: {target}) should be blocked", prog.logs())
            expect_eq(upstream.request_count, 0, "no evasive request should reach upstream", prog.logs())

            # Benign request still passes through.
            s_ok, _, _ = http_request(port, "GET", "/public/about", logs=prog.logs)
            expect_eq(s_ok, 200, "benign request after evasions", prog.logs())
