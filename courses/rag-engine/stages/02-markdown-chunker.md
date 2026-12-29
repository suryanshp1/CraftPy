---
order: 2
id: markdown-chunker
title: Markdown chunker
difficulty: easy
extension: base
estimate: 20
concepts:
  - Structure-aware chunking
  - Heading breadcrumb stacks
  - Paragraph packing and hard-split fallback
test: test_02_markdown_chunker.py
hints:
  - Match ATX headings with `re.compile(r"^(#{1,6})\s+(.+?)\s*$")`. Maintain a stack of `(level,
    heading_line)` tuples; pop while the top level is `>=` the new heading level, then push the new
    entry.
  - Split body text on blank lines (`not line.strip()`). Whenever a heading appears, flush both the
    current paragraph and the current packed chunk buffer so every chunk keeps a single `section`
    breadcrumb.
  - Pack consecutive paragraphs with `"\n\n"` when `len(buf) + 2 + len(para) <= max_chars`. If a
    single paragraph exceeds `max_chars`, flush `buf` and hard-split it into `[para[i:i+max_chars]
    for i in range(0, len(para), max_chars)]`.
ref_files:
  - app/main.py
check:
  question: Why preserve heading breadcrumbs (e.g., `Auth > Token Rotation`) when chunking Markdown docs?
  options:
    - To increase token count
    - So a paragraph like "Expire it after 15 minutes" keeps its subject context during retrieval
      and citation
    - Markdown files cannot be split on blank lines
  answer: 1
  explanation: Structure-aware chunking prevents orphaned pronouns and keeps section hierarchy visible
    to both rankers and LLMs.
---

Fixed character windows frequently slice right through headings, code notes, or related
paragraphs, stripping away the context that tells an LLM *what section* a passage came from.
A **Markdown-aware chunker** tracks the heading hierarchy and packs whole paragraphs up to a
character budget.

## Your task

Implement the `chunk-md` subcommand in `app/main.py`:

```bash
python -m app.main chunk-md <file> --doc-id <id> --max-chars <M>
```

Emit a JSON array of objects containing the active heading breadcrumb:

```json
[
  {"chunk_id": "g#0", "doc_id": "g", "section": "# Guide", "text": "Intro one.\n\nIntro two."},
  {"chunk_id": "g#1", "doc_id": "g", "section": "# Guide > ## Setup", "text": "Install Python."}
]
```

- `section` joins active headings with `" > "` (e.g. `"# Guide > ## Setup > ### Local"`), or `""` for text before any heading.
- Exit non-zero if `max_chars <= 0`.
- Return `[]` if the file has no body paragraphs (even if it contains headings).

## What you need to know

A **heading stack** mirrors document nesting naturally. When you encounter a heading of level `L`
(the count of leading `#` characters, 1 through 6):

1. Flush any buffered paragraph and chunk under the *previous* breadcrumb.
2. Pop entries from the stack whose level is `>= L`.
3. Push `(L, f"{hashes} {title}")`. (Also strip optional trailing ATX hashes like `## Title ##`.)

When packing consecutive paragraphs under the same heading, joining two paragraphs adds the
two-character separator `"\n\n"`. Check `len(buf) + 2 + len(para) <= max_chars` before
appending. If a single paragraph is already longer than `max_chars`, flush any existing buffer
and hard-split that paragraph into consecutive slices of length `max_chars`.

## Step by step

1. Add the `chunk-md` subparser accepting `file`, `--doc-id`, and `--max-chars` (`int`).
2. Iterate line-by-line through `text.splitlines()`.
3. On a heading match, flush the pending paragraph and buffer under the old breadcrumb, then update the heading stack.
4. On a blank line, flush the pending paragraph lines joined by `"\n"` and trimmed.
5. Inside paragraph flushing, either hard-split paragraphs longer than `max_chars`, pack with `"\n\n"` if it fits, or flush the buffer and start a new chunk.
6. After the loop ends, flush any remaining paragraph and buffer, assigning sequential `chunk_id` values `<doc_id>#0`, `<doc_id>#1`, and so on.

## Try it yourself

```bash
cat <<'EOF' > /tmp/guide.md
# Guide

Intro paragraph one.

Intro paragraph two.

## Setup

Install Python.
EOF
python -m app.main chunk-md /tmp/guide.md --doc-id g --max-chars 60
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Updating the heading stack before flushing the previous section** — that assigns the new heading's breadcrumb to the previous section's last paragraph.
- **Forgetting the `+ 2` for `"\n\n"` when packing** — checking `len(buf) + len(para) <= max_chars` lets packed chunks exceed `max_chars` by two characters.
- **Emitting empty chunks for consecutive headings** — guard `emit()` so only non-empty text chunks are added to the output list.
