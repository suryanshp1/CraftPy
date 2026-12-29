"""Stage 8 — Tune detection decisions: threshold boundaries and monitor vs enforce mode."""

from fw_helpers import MockUpstream, firewall, http_request, read_audit_log
from harness import check, expect_eq


def test_threshold_controls_allow_vs_block(tmp_path):
    # A single path traversal "../" triggers lfi-dotdot (+4) without /etc/passwd (+5).
    single_signal = "/api/view?doc=../summary.txt"
    multi_signal = "/api/view?doc=../../../../etc/passwd"

    # Strict threshold (4) blocks the single signal.
    with MockUpstream() as upstream:
        with firewall(upstream.url, threshold=4, mode="enforce") as (port, prog):
            s, _, _ = http_request(port, "GET", single_signal, logs=prog.logs)
            expect_eq(s, 403, "threshold=4 should block score>=4 request", prog.logs())

    # Relaxed threshold (12) allows single signal (4) but blocks high-score multi-signal attacks.
    log_relaxed = tmp_path / "relaxed.jsonl"
    with MockUpstream() as upstream:
        with firewall(upstream.url, log_path=log_relaxed, threshold=12, mode="enforce") as (port, prog):
            s_low, _, _ = http_request(port, "GET", single_signal, logs=prog.logs)
            expect_eq(s_low, 200, "threshold=12 should allow lower-score request", prog.logs())

            s_high, _, _ = http_request(port, "GET", multi_signal, logs=prog.logs)
            expect_eq(s_high, 403, "threshold=12 should still block high-score multi-signal attack", prog.logs())


def test_monitor_mode_forwards_and_logs_would_block(tmp_path):
    log_file = tmp_path / "monitor.jsonl"
    attack = "/api/comment?text=%3Cscript%3Ealert(1)%3C/script%3E"

    with MockUpstream() as upstream:
        with firewall(upstream.url, log_path=log_file, threshold=5, mode="monitor") as (port, prog):
            status, _, _ = http_request(port, "GET", attack, logs=prog.logs)
            expect_eq(status, 200, "monitor mode must forward attack instead of blocking", prog.logs())
            expect_eq(upstream.request_count, 1, "monitor mode forwards request to upstream", prog.logs())

            entries = read_audit_log(log_file, prog.logs)
            mon = [e for e in entries if e.get("action") == "monitor"]
            check(len(mon) == 1, f"Expected 1 monitor log entry, got {entries!r}", prog.logs())
            check(mon[0].get("would_block") is True, f"Expected would_block=True in {mon[0]!r}", prog.logs())
            check(mon[0].get("score", 0) >= 5, f"Expected score >= 5 in {mon[0]!r}", prog.logs())
