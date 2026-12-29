"""Stage 11 — Virtually patch an endpoint: route & parameter-specific emergency rules."""

import json

from fw_helpers import MockUpstream, firewall, http_request, parse_json_body, read_audit_log, write_rules
from harness import check, expect_eq


def test_virtual_patches_protect_specific_routes_and_params(tmp_path):
    rules_file = write_rules(
        tmp_path / "patches.json",
        {
            "virtual_patches": [
                {
                    "id": "VP-SORT-01",
                    "method": "GET",
                    "path": "/api/users",
                    "param": "sort",
                    "allow": ["name", "created_at"],
                },
                {
                    "id": "VP-ROLE-02",
                    "method": "POST",
                    "path": "/api/profile",
                    "param": "role",
                    "deny_pattern": "^(admin|superuser)$",
                },
                {
                    "id": "VP-ITEM-03",
                    "method": "GET",
                    "path": "/api/items/*",
                    "param": "version",
                    "allow_pattern": "^[0-9]+$",
                },
            ]
        },
    )
    log_file = tmp_path / "vp.jsonl"

    with MockUpstream() as upstream:
        with firewall(upstream.url, rules_path=rules_file, log_path=log_file) as (port, prog):
            # Allowed value on patched route passes.
            s1, _, _ = http_request(port, "GET", "/api/users?sort=name", logs=prog.logs)
            expect_eq(s1, 200, "allowlisted sort value", prog.logs())

            # Absent optional parameter passes.
            s2, _, _ = http_request(port, "GET", "/api/users", logs=prog.logs)
            expect_eq(s2, 200, "patched route without param", prog.logs())

            # Unexpected value blocked by VP-SORT-01.
            s3, _, b3 = http_request(port, "GET", "/api/users?sort=password_hash", logs=prog.logs)
            expect_eq(s3, 403, "disallowed sort value", prog.logs())
            check("VP-SORT-01" in parse_json_body(b3, prog.logs).get("reason", ""), "reason must name patch ID VP-SORT-01", prog.logs())

            # HTTP Parameter Pollution (good + bad) is blocked.
            s4, _, _ = http_request(port, "GET", "/api/users?sort=name&sort=secret_col", logs=prog.logs)
            expect_eq(s4, 403, "HPP duplicate param with disallowed value must be blocked", prog.logs())

            # Unrelated route with same param name is NOT affected.
            s5, _, _ = http_request(port, "GET", "/api/reports?sort=password_hash", logs=prog.logs)
            expect_eq(s5, 200, "unrelated route must not be affected by virtual patch", prog.logs())

            # JSON body deny_pattern patch blocks role escalation.
            s6, _, b6 = http_request(
                port,
                "POST",
                "/api/profile",
                headers={"Content-Type": "application/json"},
                body=json.dumps({"display_name": "Bob", "role": "admin"}),
                logs=prog.logs,
            )
            expect_eq(s6, 403, "virtual patch on JSON role=admin", prog.logs())
            check("VP-ROLE-02" in parse_json_body(b6, prog.logs).get("reason", ""), "reason must name patch ID VP-ROLE-02", prog.logs())

            # Benign JSON role passes.
            s7, _, _ = http_request(
                port,
                "POST",
                "/api/profile",
                headers={"Content-Type": "application/json"},
                body=json.dumps({"display_name": "Bob", "role": "member"}),
                logs=prog.logs,
            )
            expect_eq(s7, 200, "benign role=member passes", prog.logs())

            # Wildcard path + allow_pattern patch.
            s8, _, _ = http_request(port, "GET", "/api/items/42?version=3", logs=prog.logs)
            expect_eq(s8, 200, "numeric version on wildcard path", prog.logs())
            s9, _, _ = http_request(port, "GET", "/api/items/42?version=3beta", logs=prog.logs)
            expect_eq(s9, 403, "non-numeric version on wildcard path", prog.logs())

            entries = read_audit_log(log_file, prog.logs)
            vp_blocks = [e for e in entries if e.get("action") == "block" and any("virtual_patch:" in r for r in e.get("rules", []))]
            check(len(vp_blocks) == 4, f"Expected 4 virtual_patch block log entries, got {vp_blocks!r}", prog.logs())
