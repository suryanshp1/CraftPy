"""Stage 1 — Sliding-window character chunker."""

import tempfile

from harness import check, expect_eq
from rag_helpers import parse_json_output, run_expect_fail, run_ok, write_text


def test_overlapping_chunks():
    with tempfile.TemporaryDirectory() as tmp:
        path = write_text(tmp, "doc.txt", "abcdefghij")
        res = run_ok("chunk", path, "--doc-id", "d1", "--size", "4", "--overlap", "1")
        chunks = parse_json_output(res.stdout, res.logs)
        expect_eq(
            chunks,
            [
                {"chunk_id": "d1#0", "doc_id": "d1", "start": 0, "end": 4, "text": "abcd"},
                {"chunk_id": "d1#1", "doc_id": "d1", "start": 3, "end": 7, "text": "defg"},
                {"chunk_id": "d1#2", "doc_id": "d1", "start": 6, "end": 10, "text": "ghij"},
            ],
            "sliding chunks",
            res.logs,
        )


def test_no_overlap_and_short_tail():
    with tempfile.TemporaryDirectory() as tmp:
        path = write_text(tmp, "doc.txt", "0123456")
        res = run_ok("chunk", path, "--doc-id", "note", "--size", "3", "--overlap", "0")
        chunks = parse_json_output(res.stdout, res.logs)
        expect_eq(len(chunks), 3, "chunk count", res.logs)
        expect_eq(chunks[0]["text"], "012", "chunk 0 text", res.logs)
        expect_eq(chunks[1]["text"], "345", "chunk 1 text", res.logs)
        expect_eq(chunks[2], {"chunk_id": "note#2", "doc_id": "note", "start": 6, "end": 7, "text": "6"}, "final short chunk", res.logs)


def test_text_shorter_than_size_and_empty():
    with tempfile.TemporaryDirectory() as tmp:
        short_path = write_text(tmp, "short.txt", "hi")
        res = run_ok("chunk", short_path, "--doc-id", "s", "--size", "10", "--overlap", "2")
        expect_eq(
            parse_json_output(res.stdout, res.logs),
            [{"chunk_id": "s#0", "doc_id": "s", "start": 0, "end": 2, "text": "hi"}],
            "single short chunk",
            res.logs,
        )

        empty_path = write_text(tmp, "empty.txt", "")
        res2 = run_ok("chunk", empty_path, "--doc-id", "e", "--size", "5", "--overlap", "1")
        expect_eq(parse_json_output(res2.stdout, res2.logs), [], "empty file chunks", res2.logs)


def test_invalid_overlap_and_size_rejected():
    with tempfile.TemporaryDirectory() as tmp:
        path = write_text(tmp, "doc.txt", "abcdef")
        run_expect_fail("chunk", path, "--doc-id", "x", "--size", "4", "--overlap", "4")
        run_expect_fail("chunk", path, "--doc-id", "x", "--size", "4", "--overlap", "6")
        run_expect_fail("chunk", path, "--doc-id", "x", "--size", "4", "--overlap", "-1")
        run_expect_fail("chunk", path, "--doc-id", "x", "--size", "0", "--overlap", "0")


def test_exact_no_redundant_tail():
    with tempfile.TemporaryDirectory() as tmp:
        path = write_text(tmp, "doc.txt", "abcde")
        res = run_ok("chunk", path, "--doc-id", "r", "--size", "4", "--overlap", "2")
        chunks = parse_json_output(res.stdout, res.logs)
        check(len(chunks) == 2, f"Expected 2 chunks (no redundant tail), got {chunks}", res.logs)
        expect_eq(chunks[0]["text"], "abcd", "chunk 0", res.logs)
        expect_eq(chunks[1]["text"], "cde", "chunk 1", res.logs)
