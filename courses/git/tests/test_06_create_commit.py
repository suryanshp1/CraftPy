"""Stage 6 — Create a commit with `commit-tree <tree_sha> -p <parent_sha> -m <msg>`."""
import re
import tempfile
from pathlib import Path

from git_helpers import build_commit_content, build_tree_content, init_repo, read_object, write_object
from harness import check, expect_eq, run_program

PERSON_RE = re.compile(r"^.+ <.+> \d+ [+-]\d{4}$")


def test_commit_tree_with_parent():
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        git_dir = init_repo(repo)

        blob = write_object(git_dir, "blob", b"hello commit\n")
        tree = write_object(git_dir, "tree", build_tree_content([("100644", "README.md", blob)]))
        parent = write_object(git_dir, "commit", build_commit_content(tree, "initial commit"))

        msg = "add greeting commit"
        res = run_program("commit-tree", tree, "-p", parent, "-m", msg, cwd=repo)
        expect_eq(res.returncode, 0, "exit code of `commit-tree`", res.logs)
        commit_sha = res.stdout.strip()
        check(
            len(commit_sha) == 40 and all(c in "0123456789abcdef" for c in commit_sha),
            f"Expected a 40-char lowercase hex SHA-1, got {commit_sha!r}.",
            res.logs,
        )

        obj_type, raw_body = read_object(git_dir, commit_sha)
        expect_eq(obj_type, "commit", "stored object type", res.logs)
        body = raw_body.decode("utf-8")
        headers, sep, commit_msg = body.partition("\n\n")
        check(bool(sep), "Commit body must separate headers and message with a blank line (\\n\\n).", res.logs)

        header_lines = headers.splitlines()
        check(header_lines[0] == f"tree {tree}", f"First commit header must be 'tree {tree}', got {header_lines[0]!r}.", res.logs)
        check(f"parent {parent}" in header_lines, f"Expected header 'parent {parent}' in commit headers: {header_lines}.", res.logs)

        authors = [ln[len("author "):] for ln in header_lines if ln.startswith("author ")]
        committers = [ln[len("committer "):] for ln in header_lines if ln.startswith("committer ")]
        check(len(authors) == 1 and PERSON_RE.match(authors[0]), f"Invalid or missing author line: {authors!r}. Expected 'Name <email> <unix_ts> +0000'.", res.logs)
        check(len(committers) == 1 and PERSON_RE.match(committers[0]), f"Invalid or missing committer line: {committers!r}. Expected 'Name <email> <unix_ts> +0000'.", res.logs)
        expect_eq(commit_msg.rstrip("\n"), msg, "commit message", res.logs)


def test_commit_tree_root_without_parent():
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        git_dir = init_repo(repo)
        blob = write_object(git_dir, "blob", b"root\n")
        tree = write_object(git_dir, "tree", build_tree_content([("100644", "a.txt", blob)]))

        res = run_program("commit-tree", tree, "-m", "root commit", cwd=repo)
        expect_eq(res.returncode, 0, "exit code of root `commit-tree`", res.logs)
        commit_sha = res.stdout.strip()
        obj_type, raw_body = read_object(git_dir, commit_sha)
        expect_eq(obj_type, "commit", "root commit object type", res.logs)
        text = raw_body.decode("utf-8")
        check(f"tree {tree}\n" in text, "Root commit must reference the tree SHA.", res.logs)
        check("\nparent " not in text, "Root commit must not have a `parent` line.", res.logs)
        expect_eq(text.partition("\n\n")[2].rstrip("\n"), "root commit", "root commit message", res.logs)
