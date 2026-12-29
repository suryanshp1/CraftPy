"""Stage 1 — Print a prompt: shell writes '$ ' to stdout."""
from shell_helpers import start_shell


def test_prints_prompt():
    with start_shell() as sh:
        sh.expect("$ ", timeout=2)
