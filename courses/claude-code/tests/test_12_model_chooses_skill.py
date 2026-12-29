"""Stage 12 — Let the model choose a skill via the Skill tool."""
from harness import check, expect_eq
from agent_helpers import (
    all_message_text,
    assistant_text,
    assistant_tool_calls,
    mock_llm,
    run_agent,
    tool_messages,
    write_skill,
)


def test_model_invokes_skill_tool_on_demand(tmp_path):
    skills_dir = tmp_path / "skills"
    write_skill(
        skills_dir,
        "release-notes",
        name="release-notes",
        description="Draft clear release notes from git history.",
        body="RELEASE_TEMPLATE_99: group changes into Added, Fixed, and Breaking for $ARGUMENTS.",
    )
    write_skill(
        skills_dir,
        "sql-tuning",
        name="sql-tuning",
        description="Optimize slow SQL queries.",
        body="SQL_TUNING_BODY_UNRELATED",
    )

    script = [
        assistant_tool_calls(
            ("sk_1", "Skill", {"skill": "release-notes", "args": "v2.4.0"})
        ),
        assistant_text("Drafted release notes for v2.4.0."),
    ]
    with mock_llm(script) as llm:
        res = run_agent(
            "Please prepare release notes for v2.4.0.",
            llm,
            "--skills-dir",
            str(skills_dir),
            cwd=tmp_path,
        )
        turn0_text = all_message_text(llm.requests[0])
        check("RELEASE_TEMPLATE_99" not in turn0_text, "Skill body must not be loaded before Skill tool call.", res.logs)
        tmsgs = tool_messages(llm.requests[1])
        check(len(tmsgs) == 1, f"Expected 1 tool result after Skill call, got {tmsgs!r}.", res.logs)
        body = tmsgs[0].get("content") or ""
        check(
            "RELEASE_TEMPLATE_99: group changes into Added, Fixed, and Breaking for v2.4.0." in body,
            f"Expected rendered skill body with args in tool message, got {body!r}.",
            res.logs,
        )
        check("SQL_TUNING_BODY_UNRELATED" not in body, "Unrelated skill body leaked into tool result.", res.logs)
        expect_eq(res.stdout.strip(), "Drafted release notes for v2.4.0.", "final output", res.logs)
