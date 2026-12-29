"""Stage 38 — Displaying registered completion specifications."""
from shell_helpers import run_cmd, start_shell


def test_display_complete_specs():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
        run_cmd(sh, "complete -C /bin/echo tool_b")
        run_cmd(sh, "complete -W 'up down' tool_a")
        out = run_cmd(sh, "complete -p")
        assert "complete -W 'up down' tool_a" in out
        assert "complete -C /bin/echo tool_b" in out
        assert out.index("tool_a") < out.index("tool_b")
        run_cmd(sh, "complete -p tool_b", "complete -C /bin/echo tool_b")
