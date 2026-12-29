"""Stage 2 — Read a blob object with `cat-file -p <sha>`."""
import random
import string
import tempfile
from pathlib import Path

from git_helpers import init_repo, write_object
from harness import expect_eq, run_program


def _random_text(n: int = 24) -> bytes:
    alphabet = string.ascii_letters + string.digits + " _-"
    return "".join(random.choice(alphabet) for _ in range(n)).encode("utf-8")


def test_cat_file_reads_blob_exactly():
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        git_dir = init_repo(repo)
        content = b"hello git blob: " + _random_text()
        sha = write_object(git_dir, "blob", content)

        res = run_program("cat-file", "-p", sha, cwd=repo)
        expect_eq(res.returncode, 0, "exit code of `cat-file -p`", res.logs)
        expect_eq(res.stdout_bytes, content, "blob content printed to stdout (no extra newline)", res.logs)


def test_cat_file_preserves_multiline_and_binary_bytes():
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        git_dir = init_repo(repo)
        content = b"line 1\nline 2\nwith\x00null\x01bytes\n"
        sha = write_object(git_dir, "blob", content)

        res = run_program("cat-file", "-p", sha, cwd=repo)
        expect_eq(res.returncode, 0, "exit code of `cat-file -p`", res.logs)
        expect_eq(res.stdout_bytes, content, "raw blob bytes printed to stdout", res.logs)
