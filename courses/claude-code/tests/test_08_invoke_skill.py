"""Stage 8 — Invoke a skill by name: `/skill-name` loads its body."""
from harness import check, expect_eq
from agent_helpers import all_message_text, assistant_text, mock_llm, run_agent, write_skill


def test_slash_command_loads_skill_body(tmp_path):
    skills_dir = tmp_path / "skills"
    write_skill(
        skills_dir,
        "security-check",
        name="security-check",
        description="Review code for vulnerabilities.",
        body="CHECKLIST_MARKER: always verify SQL parameterization and path traversal.",
    )

    with mock_llm([assistant_text("Security review complete.")]) as llm:
        res = run_agent("/security-check", llm, "--skills-dir", str(skills_dir), cwd=tmp_path)
        text = all_message_text(llm.requests[0])
        check(
            "CHECKLIST_MARKER: always verify SQL parameterization" in text,
            f"Expected skill body to be loaded for /security-check. Got messages: {text!r}",
            res.logs,
        )
        expect_eq(res.stdout.strip(), "Security review complete.", "stdout reply", res.logs)
