"""Stage 10 — Stack multiple skills: load multiple leading /skill invocations in order."""
from harness import check
from agent_helpers import all_message_text, assistant_text, mock_llm, run_agent, write_skill


def test_stacks_multiple_skills_in_order(tmp_path):
    skills_dir = tmp_path / "skills"
    write_skill(
        skills_dir,
        "style",
        name="style",
        description="Enforce repository style.",
        body="RULE_ONE_STYLE: enforce snake_case for $ARGUMENTS",
    )
    write_skill(
        skills_dir,
        "security",
        name="security",
        description="Check security invariants.",
        body="RULE_TWO_SECURITY: sanitize inputs in $ARGUMENTS",
    )

    with mock_llm([assistant_text("Both skills applied.")]) as llm:
        res = run_agent(
            "/style /security auth.py",
            llm,
            "--skills-dir",
            str(skills_dir),
            cwd=tmp_path,
        )
        text = all_message_text(llm.requests[0])
        idx_style = text.find("RULE_ONE_STYLE: enforce snake_case for auth.py")
        idx_sec = text.find("RULE_TWO_SECURITY: sanitize inputs in auth.py")
        check(idx_style >= 0, f"First stacked skill 'style' missing or args not applied. Got: {text!r}", res.logs)
        check(idx_sec >= 0, f"Second stacked skill 'security' missing or args not applied. Got: {text!r}", res.logs)
        check(idx_style < idx_sec, "Stacked skills must preserve invocation order (style before security).", res.logs)
