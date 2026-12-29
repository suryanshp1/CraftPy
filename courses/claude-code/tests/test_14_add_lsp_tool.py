"""Stage 14 — Add the LSP tool: advertise LSP schema when --lsp-cmd is provided."""
from harness import check, expect_eq
from agent_helpers import assistant_text, find_tool, lsp_cmd, mock_llm, run_agent, tool_names


def test_advertises_lsp_tool_schema(tmp_path):
    with mock_llm([assistant_text("LSP tool ready.")]) as llm:
        res = run_agent(
            "Check code intelligence tools.",
            llm,
            "--lsp-cmd",
            lsp_cmd(),
            cwd=tmp_path,
        )
        fn = find_tool(llm.requests[0], "LSP")
        check(
            fn is not None,
            f"Expected 'LSP' tool when --lsp-cmd is provided. Found: {tool_names(llm.requests[0])}",
            res.logs,
        )
        params = fn.get("parameters") or {}
        props = params.get("properties") or {}
        for key in ("operation", "file_path", "line", "character"):
            check(key in props, f"LSP tool missing parameter {key!r}. Got: {props!r}", res.logs)
        ops = props["operation"].get("enum") or []
        for op in ("goToDefinition", "findReferences", "diagnostics"):
            check(op in ops, f"LSP operation enum missing {op!r}. Got: {ops!r}", res.logs)
        expect_eq(res.stdout.strip(), "LSP tool ready.", "stdout reply", res.logs)
