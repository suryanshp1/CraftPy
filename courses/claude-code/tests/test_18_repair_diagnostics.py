"""Stage 18 — Repair edits with diagnostics: surface publishDiagnostics after Write."""
from harness import check, expect_eq
from agent_helpers import (
    assistant_text,
    assistant_tool_calls,
    lsp_cmd,
    mock_llm,
    run_agent,
    tool_messages,
)


def test_surfaces_diagnostics_and_repairs_broken_write(tmp_path):
    broken_code = "def add(a, b):\n    return a +\n"
    fixed_code = "def add(a, b):\n    return a + b\n"

    script = [
        assistant_tool_calls(
            ("write_bad", "Write", {"file_path": "calc.py", "content": broken_code})
        ),
        assistant_tool_calls(
            ("write_fix", "Write", {"file_path": "calc.py", "content": fixed_code})
        ),
        assistant_text("Fixed SyntaxError in calc.py."),
    ]
    with mock_llm(script) as llm:
        res = run_agent(
            "Implement add(a, b) in calc.py and fix any diagnostics.",
            llm,
            "--lsp-cmd",
            lsp_cmd(),
            cwd=tmp_path,
        )
        tmsgs = {m.get("tool_call_id"): m.get("content", "") for m in tool_messages(llm.requests[2])}
        bad_out = tmsgs.get("write_bad", "")
        check(
            "Diagnostics" in bad_out and "SyntaxError" in bad_out,
            f"Expected Write tool to include LSP SyntaxError diagnostics. Got: {bad_out!r}",
            res.logs,
        )
        fix_out = tmsgs.get("write_fix", "")
        check(
            "SyntaxError" not in fix_out and "Diagnostics:" not in fix_out,
            f"Expected clean Write result after repairing syntax error. Got: {fix_out!r}",
            res.logs,
        )
        expect_eq((tmp_path / "calc.py").read_text(encoding="utf-8"), fixed_code, "repaired calc.py", res.logs)
        expect_eq(res.stdout.strip(), "Fixed SyntaxError in calc.py.", "final output", res.logs)
