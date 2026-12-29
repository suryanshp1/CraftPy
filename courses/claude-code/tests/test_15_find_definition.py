"""Stage 15 — Find the implementation: LSP goToDefinition across files."""
from harness import check, expect_eq
from agent_helpers import (
    assistant_text,
    assistant_tool_calls,
    lsp_cmd,
    mock_llm,
    run_agent,
    tool_messages,
)


def test_go_to_definition_finds_cross_file_function(tmp_path):
    (tmp_path / "math_utils.py").write_text(
        "# helper module\n"
        "\n"
        "def calculate_tax(amount):\n"
        "    return amount * 0.15\n",
        encoding="utf-8",
    )
    (tmp_path / "caller.py").write_text(
        "from math_utils import calculate_tax\n"
        "\n"
        "def checkout(total):\n"
        "    return calculate_tax(total)\n",
        encoding="utf-8",
    )

    script = [
        assistant_tool_calls(
            (
                "lsp_def",
                "LSP",
                {
                    "operation": "goToDefinition",
                    "file_path": "caller.py",
                    "line": 4,
                    "character": 15,
                },
            )
        ),
        assistant_text("Defined in math_utils.py:3."),
    ]
    with mock_llm(script) as llm:
        res = run_agent(
            "Find the definition of calculate_tax called in caller.py.",
            llm,
            "--lsp-cmd",
            lsp_cmd(),
            cwd=tmp_path,
        )
        tmsgs = tool_messages(llm.requests[1])
        check(len(tmsgs) == 1, f"Expected 1 tool message, got {tmsgs!r}.", res.logs)
        out = tmsgs[0].get("content") or ""
        check(
            "math_utils.py:3" in out,
            f"Expected definition location containing 'math_utils.py:3', got {out!r}.",
            res.logs,
        )
        expect_eq(res.stdout.strip(), "Defined in math_utils.py:3.", "final output", res.logs)
