"""Stage 7 — Add ML detection: pure-Python character n-gram Naive Bayes scorer."""

from fw_helpers import MockUpstream, firewall, http_request, read_audit_log, write_rules
from harness import check, expect_eq


def test_ml_scorer_logs_probabilities_and_learns_from_training_data(tmp_path):
    log_file = tmp_path / "audit.jsonl"
    with MockUpstream() as upstream:
        with firewall(upstream.url, log_path=log_file, threshold=5) as (port, prog):
            s_ben, _, _ = http_request(port, "GET", "/search?q=running+shoes", logs=prog.logs)
            expect_eq(s_ben, 200, "benign search status", prog.logs())

            s_mal, _, _ = http_request(port, "GET", "/api/login?u=admin%27%20or%20%271%27=%271", logs=prog.logs)
            expect_eq(s_mal, 403, "malicious payload status", prog.logs())

            entries = read_audit_log(log_file, prog.logs)
            ben_entry = next(e for e in entries if e.get("path") == "/search")
            mal_entry = next(e for e in entries if e.get("path") == "/api/login")
            check(
                isinstance(ben_entry.get("ml_score"), (int, float)) and 0.0 <= ben_entry["ml_score"] <= 1.0,
                f"Expected numeric ml_score in [0, 1] for benign request, got {ben_entry!r}",
                prog.logs(),
            )
            check(
                isinstance(mal_entry.get("ml_score"), (int, float)) and 0.0 <= mal_entry["ml_score"] <= 1.0,
                f"Expected numeric ml_score in [0, 1] for malicious request, got {mal_entry!r}",
                prog.logs(),
            )
            check(
                mal_entry["ml_score"] > ben_entry["ml_score"],
                f"Expected malicious ml_score ({mal_entry['ml_score']}) > benign ({ben_entry['ml_score']})",
                prog.logs(),
            )

    # Verify the model actually learns from custom labeled training examples.
    rules_file = write_rules(
        tmp_path / "ml_rules.json",
        {
            "ml_training": {
                "benign": [
                    "/docs/alpha-guide",
                    "/docs/beta-guide",
                    "/catalog/books?page=1",
                    "/catalog/music?page=2",
                    "/profile/settings?lang=en",
                    "/help/getting-started",
                ],
                "malicious": [
                    "xqzw_probe_01::zz",
                    "xqzw_probe_02::zz",
                    "xqzw_probe_03::zz",
                    "xqzw_probe_04::zz",
                    "xqzw_probe_05::zz",
                    "xqzw_probe_06::zz",
                ],
            },
            "ml_threshold": 0.70,
            "ml_weight": 5,
        },
    )
    ml_log = tmp_path / "ml_custom.jsonl"
    with MockUpstream() as upstream:
        with firewall(upstream.url, rules_path=rules_file, log_path=ml_log, threshold=5) as (port, prog):
            s_ok, _, _ = http_request(port, "GET", "/docs/gamma-guide", logs=prog.logs)
            expect_eq(s_ok, 200, "novel benign docs request", prog.logs())

            s_hit, _, _ = http_request(port, "GET", "/api/test?v=xqzw_probe_99::zz", logs=prog.logs)
            expect_eq(s_hit, 403, "novel pattern similar to ML malicious training set should be blocked", prog.logs())
            entries = read_audit_log(ml_log, prog.logs)
            hit_entry = next(e for e in entries if e.get("path") == "/api/test")
            check("ml-suspicious" in hit_entry.get("rules", []), f"Expected 'ml-suspicious' rule in {hit_entry!r}", prog.logs())
