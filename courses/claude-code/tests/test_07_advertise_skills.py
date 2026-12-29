"""Stage 7 — Advertise skills to the LLM: progressive disclosure from SKILL.md."""
from harness import check, expect_eq
from agent_helpers import (
    all_message_text,
    assistant_text,
    find_tool,
    mock_llm,
    run_agent,
    tool_names,
    write_skill,
)


def test_advertises_skill_catalog_without_full_body(tmp_path):
    skills_dir = tmp_path / "skills"
    write_skill(
        skills_dir,
        "code-review",
        name="code-review",
        description="Audit diffs for bugs, edge cases, and style issues.",
        body="SECRET_BODY_MARKER_NEVER_EAGERLY_LOADED",
    )
    write_skill(
        skills_dir,
        "commit-msg",
        name="commit-msg",
        description="Write concise conventional commit messages.",
        body="ANOTHER_HIDDEN_BODY_MARKER",
    )

    with mock_llm([assistant_text("Ready to use skills.")]) as llm:
        res = run_agent("Hi there", llm, "--skills-dir", str(skills_dir), cwd=tmp_path)
        req = llm.requests[0]
        text = all_message_text(req)
        check("code-review" in text, "Expected skill name 'code-review' in prompt context.", res.logs)
        check("Audit diffs for bugs" in text, "Expected skill description in prompt context.", res.logs)
        check("commit-msg" in text, "Expected skill name 'commit-msg' in prompt context.", res.logs)
        check(
            "SECRET_BODY_MARKER_NEVER_EAGERLY_LOADED" not in text,
            "Progressive disclosure violated: full SKILL.md body was sent before invocation.",
            res.logs,
        )
        check(
            find_tool(req, "Skill") is not None,
            f"Expected 'Skill' tool to be advertised when skills are present. Found: {tool_names(req)}",
            res.logs,
        )
        expect_eq(res.stdout.strip(), "Ready to use skills.", "stdout reply", res.logs)
