"""Stage 1 — Initialize the .git directory."""
import tempfile
from pathlib import Path

from harness import check, expect_eq, run_program


def test_init_creates_git_structure():
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        res = run_program("init", cwd=repo)
        expect_eq(res.returncode, 0, "exit code of `init`", res.logs)

        git_dir = repo / ".git"
        check(git_dir.is_dir(), "Expected `.git/` directory to be created.", res.logs)
        check((git_dir / "objects").is_dir(), "Expected `.git/objects/` directory to be created.", res.logs)
        check((git_dir / "refs").is_dir(), "Expected `.git/refs/` directory to be created.", res.logs)

        head = git_dir / "HEAD"
        check(head.is_file(), "Expected `.git/HEAD` file to be created.", res.logs)
        content = head.read_text(encoding="ascii")
        check(
            content in ("ref: refs/heads/main\n", "ref: refs/heads/master\n"),
            f"Expected `.git/HEAD` to contain 'ref: refs/heads/main\\n' (or master), got {content!r}.",
            res.logs,
        )
