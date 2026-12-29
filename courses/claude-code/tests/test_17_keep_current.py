"""Stage 17 — Keep the analysis current: sync edits via didChange before LSP queries."""
from harness import check, expect_eq
from agent_helpers import (
    assistant_text,
    assistant_tool_calls,
    lsp_cmd,
    mock_llm,
    run_agent,
    tool_messages,
)


def test_syncs_updated_file_before_subsequent_lsp_query(tmp_path):
    (tmp_path / "service.py").write_text(
        "def run_job():\n"
        "    return 'ok'\n",
        encoding="utf-8",
    )
    (tmp_path / "main.py").write_text(
        "from service import run_job\n"
        "\n"
        "result = run_job()\n",
        encoding="utf-8",
    )

    updated_service = (
        "# header line 1\n"
        "# header line 2\n"
        "# header line 3\n"
        "# header line 4\n"
        "\n"
        "def run_job():\n"
        "    return 'updated'\n"
    )

    script = [
        assistant_tool_calls(
            ("def_before", "LSP", {"operation": "goToDefinition", "file_path": "main.py", "line": 3, "character": 12})
        ),
        assistant_tool_calls(
            ("edit_svc", "Write", {"file_path": "service.py", "content": updated_service})
        ),
        assistant_tool_calls(
            ("def_after", "LSP", {"operation": "goToDefinition", "file_path": "main.py", "line": 3, "character": 12})
        ),
        assistant_text("Definition moved from line 1 to line 6."),
    ]
    with mock_llm(script) as llm:
        res = run_agent(
            "Locate run_job before and after editing service.py.",
            llm,
            "--lsp-cmd",
            lsp_cmd(),
            cwd=tmp_path,
        )
        tmsgs = {m.get("tool_call_id"): m.get("content", "") for m in tool_messages(llm.requests[3])}
        check(
            "service.py:1" in tmsgs.get("def_before", ""),
            f"Expected initial definition at service.py:1, got {tmsgs.get('def_before')!r}.",
            res.logs,
        )
        check(
            "service.py:6" in tmsgs.get("def_after", ""),
            f"Expected updated definition at service.py:6 after didChange, got {tmsgs.get('def_after')!r}.",
            res.logs,
        )
        expect_eq(res.stdout.strip(), "Definition moved from line 1 to line 6.", "final output", res.logs)
