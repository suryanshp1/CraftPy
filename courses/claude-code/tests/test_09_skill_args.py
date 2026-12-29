"""Stage 9 — Pass arguments to a skill: substitute $ARGUMENTS and positional args."""
from harness import check
from agent_helpers import all_message_text, assistant_text, mock_llm, run_agent, write_skill


def test_substitutes_dollar_arguments(tmp_path):
    skills_dir = tmp_path / "skills"
    write_skill(
        skills_dir,
        "explain",
        name="explain",
        description="Explain a topic clearly.",
        body="Explain the following topic with a concrete example: $ARGUMENTS",
    )

    with mock_llm([assistant_text("Done.")]) as llm:
        res = run_agent("/explain consistent hashing", llm, "--skills-dir", str(skills_dir), cwd=tmp_path)
        text = all_message_text(llm.requests[0])
        check(
            "Explain the following topic with a concrete example: consistent hashing" in text,
            f"$ARGUMENTS was not substituted. Got: {text!r}",
            res.logs,
        )
        check("$ARGUMENTS" not in text, "Raw $ARGUMENTS placeholder remained in prompt.", res.logs)


def test_substitutes_positional_arguments(tmp_path):
    skills_dir = tmp_path / "skills"
    write_skill(
        skills_dir,
        "migrate",
        name="migrate",
        description="Migrate source to target.",
        body="Convert module $1 into $2 keeping tests green.",
    )

    with mock_llm([assistant_text("Migrated.")]) as llm:
        res = run_agent("/migrate auth.py auth_v2.py", llm, "--skills-dir", str(skills_dir), cwd=tmp_path)
        text = all_message_text(llm.requests[0])
        check(
            "Convert module auth.py into auth_v2.py keeping tests green." in text,
            f"Positional args $1/$2 not substituted. Got: {text!r}",
            res.logs,
        )
