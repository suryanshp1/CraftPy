"""Stage 2 — Heading- and paragraph-aware Markdown chunker."""

import tempfile

from harness import check, expect_eq
from rag_helpers import parse_json_output, run_ok, write_text

SAMPLE_MD = """# Guide

Intro paragraph one.

Intro paragraph two.

## Setup

Install Python.

### Local

Run the tests.

## Usage

First usage paragraph.

Second usage paragraph is longer than the first.
"""


def test_breadcrumbs_and_packing():
    with tempfile.TemporaryDirectory() as tmp:
        path = write_text(tmp, "guide.md", SAMPLE_MD)
        res = run_ok("chunk-md", path, "--doc-id", "g", "--max-chars", "60")
        chunks = parse_json_output(res.stdout, res.logs)
        expect_eq(chunks[0]["chunk_id"], "g#0", "first chunk id", res.logs)
        expect_eq(chunks[0]["doc_id"], "g", "first doc id", res.logs)
        expect_eq(chunks[0]["section"], "# Guide", "intro section breadcrumb", res.logs)
        expect_eq(chunks[0]["text"], "Intro paragraph one.\n\nIntro paragraph two.", "packed intro paragraphs", res.logs)

        by_section = [(c["section"], c["text"]) for c in chunks]
        check(
            ("# Guide > ## Setup", "Install Python.") in by_section,
            f"Missing Setup chunk in {by_section}",
            res.logs,
        )
        check(
            ("# Guide > ## Setup > ### Local", "Run the tests.") in by_section,
            f"Missing Local nested breadcrumb in {by_section}",
            res.logs,
        )
        usage_chunks = [c for c in chunks if c["section"] == "# Guide > ## Usage"]
        expect_eq(len(usage_chunks), 2, "Usage split across 2 chunks due to max-chars=60", res.logs)
        for c in chunks:
            check(len(c["text"]) <= 60, f"Chunk exceeded max-chars=60: {c}", res.logs)


def test_hard_split_oversized_paragraph():
    with tempfile.TemporaryDirectory() as tmp:
        long_para = "A" * 25
        path = write_text(tmp, "big.md", f"# Big\n\n{long_para}\n")
        res = run_ok("chunk-md", path, "--doc-id", "b", "--max-chars", "10")
        chunks = parse_json_output(res.stdout, res.logs)
        expect_eq(
            [c["text"] for c in chunks],
            ["A" * 10, "A" * 10, "A" * 5],
            "hard-split oversized paragraph",
            res.logs,
        )
        check(all(c["section"] == "# Big" for c in chunks), "All pieces must keep section breadcrumb", res.logs)
        expect_eq([c["chunk_id"] for c in chunks], ["b#0", "b#1", "b#2"], "sequential chunk ids", res.logs)


def test_preamble_and_headings_only():
    with tempfile.TemporaryDirectory() as tmp:
        pre = write_text(tmp, "pre.md", "Preamble text.\n\n# Title\n\nBody.\n")
        res = run_ok("chunk-md", pre, "--doc-id", "p", "--max-chars", "100")
        chunks = parse_json_output(res.stdout, res.logs)
        expect_eq(chunks[0]["section"], "", "preamble section should be empty", res.logs)
        expect_eq(chunks[1]["section"], "# Title", "body section breadcrumb", res.logs)

        empty = write_text(tmp, "empty.md", "# Only Heading\n\n## Another\n")
        res2 = run_ok("chunk-md", empty, "--doc-id", "e", "--max-chars", "100")
        expect_eq(parse_json_output(res2.stdout, res2.logs), [], "headings with no paragraphs yield []", res2.logs)
