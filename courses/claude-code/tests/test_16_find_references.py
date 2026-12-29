"""Stage 16 — Find the affected callers: LSP findReferences across files."""
from harness import check, expect_eq
from agent_helpers import (
    assistant_text,
    assistant_tool_calls,
    lsp_cmd,
    mock_llm,
    run_agent,
    tool_messages,
)


def test_find_references_returns_all_callers(tmp_path):
    (tmp_path / "pricing.py").write_text(
        "def apply_discount(price, pct):\n"
        "    return price * (1 - pct)\n",
        encoding="utf-8",
    )
    (tmp_path / "cart.py").write_text(
        "from pricing import apply_discount\n"
        "\n"
        "total = apply_discount(100, 0.1)\n",
        encoding="utf-8",
    )
    (tmp_path / "checkout.py").write_text(
        "import pricing\n"
        "\n"
        "final = pricing.apply_discount(200, 0.2)\n",
        encoding="utf-8",
    )

    script = [
        assistant_tool_calls(
            (
                "lsp_refs",
                "LSP",
                {
                    "operation": "findReferences",
                    "file_path": "pricing.py",
                    "line": 1,
                    "character": 5,
                },
            )
        ),
        assistant_text("Found callers in cart.py and checkout.py."),
    ]
    with mock_llm(script) as llm:
        res = run_agent(
            "Find all callers of apply_discount.",
            llm,
            "--lsp-cmd",
            lsp_cmd(),
            cwd=tmp_path,
        )
        out = tool_messages(llm.requests[1])[0].get("content") or ""
        for expected in ("pricing.py:1", "cart.py:3", "checkout.py:3"):
            check(
                expected in out,
                f"Expected reference {expected!r} in LSP output, got {out!r}.",
                res.logs,
            )
        expect_eq(res.stdout.strip(), "Found callers in cart.py and checkout.py.", "final output", res.logs)
