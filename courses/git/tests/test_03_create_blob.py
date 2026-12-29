"""Stage 3 — Create a blob object with `hash-object -w <file>`."""
import os
import tempfile
from pathlib import Path

from git_helpers import hash_object_bytes, init_repo, read_object
from harness import check, expect_eq, run_program


def test_hash_object_writes_blob_and_prints_sha():
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        git_dir = init_repo(repo)
        sample = repo / "hello.txt"
        payload = b"hello from hash-object " + os.urandom(8).hex().encode("ascii") + b"\n"
        sample.write_bytes(payload)

        expected_sha, _ = hash_object_bytes("blob", payload)
        res = run_program("hash-object", "-w", str(sample.name), cwd=repo)
        expect_eq(res.returncode, 0, "exit code of `hash-object -w`", res.logs)
        actual_sha = res.stdout.strip()
        expect_eq(actual_sha, expected_sha, "SHA-1 hash printed by `hash-object -w`", res.logs)

        obj_path = git_dir / "objects" / expected_sha[:2] / expected_sha[2:]
        check(
            obj_path.is_file(),
            f"Expected compressed blob object at {obj_path.relative_to(repo)}.",
            res.logs,
        )
        obj_type, stored = read_object(git_dir, expected_sha)
        expect_eq(obj_type, "blob", "stored Git object type", res.logs)
        expect_eq(stored, payload, "stored blob payload", res.logs)
