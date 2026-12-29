"""Stage 9 — Inspect request bodies: JSON, form-encoded and binary safety."""

import json

from fw_helpers import MockUpstream, firewall, http_request
from harness import expect_eq


def test_inspects_json_and_form_bodies_and_skips_binary():
    with MockUpstream() as upstream:
        with firewall(upstream.url, threshold=5) as (port, prog):
            # Nested XSS in JSON (using JSON unicode escape \u003c).
            bad_json = json.dumps({"user": {"bio": "\u003cscript\u003ealert(1)\u003c/script\u003e"}})
            s1, _, _ = http_request(
                port,
                "POST",
                "/api/profile",
                headers={"Content-Type": "application/json"},
                body=bad_json,
                logs=prog.logs,
            )
            expect_eq(s1, 403, "JSON body XSS should be blocked", prog.logs())

            # SQLi in form-encoded body.
            bad_form = "username=admin&note=1%20union%20select%20password%20from%20users"
            s2, _, _ = http_request(
                port,
                "POST",
                "/api/feedback",
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                body=bad_form,
                logs=prog.logs,
            )
            expect_eq(s2, 403, "form body SQLi should be blocked", prog.logs())

            # Benign JSON request reaches upstream untouched.
            good_json = json.dumps({"user": {"name": "Alice", "bio": "Backend engineer"}}).encode("utf-8")
            s3, _, b3 = http_request(
                port,
                "POST",
                "/api/profile",
                headers={"Content-Type": "application/json"},
                body=good_json,
                logs=prog.logs,
            )
            expect_eq(s3, 200, "benign JSON POST should be allowed", prog.logs())
            last = upstream.last_request()
            assert last is not None and last.body == good_json, f"Expected original JSON body forwarded verbatim\n{prog.logs()}"

            # Binary upload containing text-like bytes must NOT be blocked by text scoring.
            binary_payload = b"\x89PNG\r\n\x1a\n<script>fake-bytes-in-image"
            s4, _, _ = http_request(
                port,
                "POST",
                "/api/upload",
                headers={"Content-Type": "image/png"},
                body=binary_payload,
                logs=prog.logs,
            )
            expect_eq(s4, 200, "binary image/png body should skip text inspection", prog.logs())
            expect_eq(upstream.request_count, 2, "only benign JSON and binary uploads hit upstream", prog.logs())
