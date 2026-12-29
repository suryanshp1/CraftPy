"""Reference solution for Build your own RAG Engine (all 9 stages).

100% Python standard library — zero external dependencies, offline and deterministic.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
import math
import re
import sys
from typing import Any

TOKEN_RE = re.compile(r"[a-z0-9]+")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")


# --------------------------------------------------------------------------- #
# Text, IO & Filtering Helpers
# --------------------------------------------------------------------------- #
def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


def read_text_file(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def load_jsonl(path: str) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    with open(path, "r", encoding="utf-8") as f:
        for line_no, raw in enumerate(f, start=1):
            stripped = raw.strip()
            if not stripped:
                continue
            try:
                obj = json.loads(stripped)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON at {path}:{line_no}: {exc}") from exc
            if not isinstance(obj, dict):
                raise ValueError(f"Expected JSON object at {path}:{line_no}")
            records.append(obj)
    return records


def load_corpus(path: str) -> list[dict[str, Any]]:
    docs: list[dict[str, Any]] = []
    for row in load_jsonl(path):
        meta = row.get("metadata")
        if meta is None:
            meta = {}
        if not isinstance(meta, dict):
            raise ValueError(f"Document {row.get('id')!r} metadata must be an object")
        docs.append(
            {
                "id": str(row["id"]),
                "text": str(row["text"]),
                "metadata": meta,
            }
        )
    return docs


def parse_filters(raw_filters: list[str] | None) -> list[tuple[str, str]]:
    parsed: list[tuple[str, str]] = []
    for item in raw_filters or []:
        key, sep, value = item.partition("=")
        if not sep or not key:
            raise ValueError(f"Invalid --filter {item!r}; expected key=value")
        parsed.append((key, value))
    return parsed


def filter_docs(docs: list[dict[str, Any]], filters: list[tuple[str, str]]) -> list[dict[str, Any]]:
    if not filters:
        return docs
    matched: list[dict[str, Any]] = []
    for doc in docs:
        meta = doc["metadata"]
        if all(k in meta and str(meta[k]) == v for k, v in filters):
            matched.append(doc)
    return matched


# --------------------------------------------------------------------------- #
# Stage 1: Sliding-Window Character Chunker
# --------------------------------------------------------------------------- #
def sliding_chunk(text: str, doc_id: str, size: int, overlap: int) -> list[dict[str, Any]]:
    if size <= 0:
        raise ValueError(f"--size must be > 0, got {size}")
    if overlap < 0 or overlap >= size:
        raise ValueError(f"--overlap must satisfy 0 <= overlap < size, got overlap={overlap}, size={size}")
    if not text:
        return []

    step = size - overlap
    chunks: list[dict[str, Any]] = []
    start = 0
    idx = 0
    n = len(text)
    while start < n:
        end = min(start + size, n)
        chunks.append(
            {
                "chunk_id": f"{doc_id}#{idx}",
                "doc_id": doc_id,
                "start": start,
                "end": end,
                "text": text[start:end],
            }
        )
        if end == n:
            break
        start += step
        idx += 1
    return chunks


# --------------------------------------------------------------------------- #
# Stage 2: Heading- and Paragraph-Aware Markdown Chunker
# --------------------------------------------------------------------------- #
def _hard_split(text: str, max_chars: int) -> list[str]:
    return [text[i : i + max_chars] for i in range(0, len(text), max_chars)]


def markdown_chunk(text: str, doc_id: str, max_chars: int) -> list[dict[str, Any]]:
    if max_chars <= 0:
        raise ValueError(f"--max-chars must be > 0, got {max_chars}")

    chunks: list[dict[str, Any]] = []
    heading_stack: list[tuple[int, str]] = []
    para_lines: list[str] = []
    current_buf = ""

    def current_section() -> str:
        return " > ".join(label for _, label in heading_stack)

    def emit(chunk_text: str, section: str) -> None:
        chunks.append(
            {
                "chunk_id": f"{doc_id}#{len(chunks)}",
                "doc_id": doc_id,
                "section": section,
                "text": chunk_text,
            }
        )

    def flush_buffer(section: str) -> None:
        nonlocal current_buf
        if current_buf:
            emit(current_buf, section)
            current_buf = ""

    def flush_paragraph(section: str) -> None:
        nonlocal current_buf
        if not para_lines:
            return
        para = "\n".join(para_lines).strip()
        para_lines.clear()
        if not para:
            return

        if len(para) > max_chars:
            flush_buffer(section)
            for piece in _hard_split(para, max_chars):
                emit(piece, section)
        elif not current_buf:
            current_buf = para
        elif len(current_buf) + 2 + len(para) <= max_chars:
            current_buf = f"{current_buf}\n\n{para}"
        else:
            flush_buffer(section)
            current_buf = para

    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        m = HEADING_RE.match(line.lstrip())
        if m:
            sec = current_section()
            flush_paragraph(sec)
            flush_buffer(sec)
            hashes, title = m.group(1), m.group(2).strip()
            # Strip optional closing ATX hashes (e.g. "## Title ##")
            title = re.sub(r"\s+#+$", "", title).strip()
            level = len(hashes)
            while heading_stack and heading_stack[-1][0] >= level:
                heading_stack.pop()
            heading_stack.append((level, f"{hashes} {title}"))
        elif not line.strip():
            flush_paragraph(current_section())
        else:
            para_lines.append(line)

    sec = current_section()
    flush_paragraph(sec)
    flush_buffer(sec)
    return chunks


# --------------------------------------------------------------------------- #
# Stage 3: Okapi BM25 Inverted Index Search
# --------------------------------------------------------------------------- #
def search_bm25(
    docs: list[dict[str, Any]],
    query: str,
    top_k: int | None = None,
    k1: float = 1.5,
    b: float = 0.75,
) -> list[dict[str, Any]]:
    n_docs = len(docs)
    if n_docs == 0 or (top_k is not None and top_k <= 0):
        return []
    q_tokens = tokenize(query)
    if not q_tokens:
        return []

    postings: dict[str, list[tuple[int, int]]] = defaultdict(list)
    doc_lens: list[int] = []
    for idx, doc in enumerate(docs):
        tokens = tokenize(doc["text"])
        doc_lens.append(len(tokens))
        tf_counts = Counter(tokens)
        for term, count in tf_counts.items():
            postings[term].append((idx, count))

    avgdl = sum(doc_lens) / n_docs
    if avgdl == 0.0:
        return []

    scores: dict[int, float] = defaultdict(float)
    for term in q_tokens:
        plist = postings.get(term)
        if not plist:
            continue
        df = len(plist)
        idf = math.log(1.0 + (n_docs - df + 0.5) / (df + 0.5))
        for doc_idx, tf in plist:
            dl = doc_lens[doc_idx]
            denom = tf + k1 * (1.0 - b + b * (dl / avgdl))
            scores[doc_idx] += idf * (tf * (k1 + 1.0)) / denom

    ranked = [
        (score, docs[idx])
        for idx, score in scores.items()
        if score > 0.0
    ]
    ranked.sort(key=lambda item: (-item[0], item[1]["id"]))
    if top_k is not None:
        ranked = ranked[:top_k]

    return [
        {
            "id": doc["id"],
            "score": score,
            "text": doc["text"],
            "metadata": doc["metadata"],
        }
        for score, doc in ranked
    ]


# --------------------------------------------------------------------------- #
# Stage 4: Sparse TF-IDF Vector Search (L2 Cosine Similarity)
# --------------------------------------------------------------------------- #
def _normalize_vector(vec: dict[str, float]) -> dict[str, float]:
    norm = math.sqrt(sum(v * v for v in vec.values()))
    if norm == 0.0:
        return {}
    return {k: v / norm for k, v in vec.items()}


def _cosine_dot(a: dict[str, float], b: dict[str, float]) -> float:
    if len(a) > len(b):
        a, b = b, a
    return sum(val * b[k] for k, val in a.items() if k in b)


def search_tfidf(
    docs: list[dict[str, Any]],
    query: str,
    top_k: int | None = None,
) -> list[dict[str, Any]]:
    n_docs = len(docs)
    if n_docs == 0 or (top_k is not None and top_k <= 0):
        return []
    q_tokens = tokenize(query)
    if not q_tokens:
        return []

    doc_tfs: list[Counter[str]] = []
    df: Counter[str] = Counter()
    for doc in docs:
        tf_counts = Counter(tokenize(doc["text"]))
        doc_tfs.append(tf_counts)
        for term in tf_counts:
            df[term] += 1

    idf = {term: math.log((1.0 + n_docs) / (1.0 + count)) + 1.0 for term, count in df.items()}

    q_tf = Counter(q_tokens)
    q_raw = {
        term: (1.0 + math.log(count)) * idf[term]
        for term, count in q_tf.items()
        if term in idf
    }
    q_vec = _normalize_vector(q_raw)
    if not q_vec:
        return []

    ranked: list[tuple[float, dict[str, Any]]] = []
    for doc, tf_counts in zip(docs, doc_tfs):
        if not tf_counts:
            continue
        d_raw = {term: (1.0 + math.log(count)) * idf[term] for term, count in tf_counts.items()}
        d_vec = _normalize_vector(d_raw)
        sim = _cosine_dot(q_vec, d_vec)
        if sim > 0.0:
            ranked.append((sim, doc))

    ranked.sort(key=lambda item: (-item[0], item[1]["id"]))
    if top_k is not None:
        ranked = ranked[:top_k]

    return [
        {
            "id": doc["id"],
            "score": score,
            "text": doc["text"],
            "metadata": doc["metadata"],
        }
        for score, doc in ranked
    ]


# --------------------------------------------------------------------------- #
# Stage 6: Hybrid Reciprocal Rank Fusion (RRF)
# --------------------------------------------------------------------------- #
def search_hybrid(
    docs: list[dict[str, Any]],
    query: str,
    top_k: int | None = None,
    rrf_k: int = 60,
) -> list[dict[str, Any]]:
    if not docs or (top_k is not None and top_k <= 0):
        return []
    if rrf_k <= 0:
        raise ValueError(f"--rrf-k must be > 0, got {rrf_k}")

    bm25_hits = search_bm25(docs, query, top_k=None)
    tfidf_hits = search_tfidf(docs, query, top_k=None)

    bm25_ranks = {hit["id"]: rank for rank, hit in enumerate(bm25_hits, start=1)}
    tfidf_ranks = {hit["id"]: rank for rank, hit in enumerate(tfidf_hits, start=1)}
    doc_by_id = {doc["id"]: doc for doc in docs}

    candidate_ids = set(bm25_ranks) | set(tfidf_ranks)
    fused: list[dict[str, Any]] = []
    for doc_id in candidate_ids:
        b_rank = bm25_ranks.get(doc_id)
        t_rank = tfidf_ranks.get(doc_id)
        score = 0.0
        if b_rank is not None:
            score += 1.0 / (rrf_k + b_rank)
        if t_rank is not None:
            score += 1.0 / (rrf_k + t_rank)
        doc = doc_by_id[doc_id]
        fused.append(
            {
                "id": doc_id,
                "score": score,
                "bm25_rank": b_rank,
                "tfidf_rank": t_rank,
                "text": doc["text"],
                "metadata": doc["metadata"],
            }
        )

    fused.sort(key=lambda item: (-item["score"], item["id"]))
    if top_k is not None:
        fused = fused[:top_k]
    return fused


# --------------------------------------------------------------------------- #
# Stage 7: Deterministic Cross-Feature Reranker
# --------------------------------------------------------------------------- #
def _min_span_proximity(doc_tokens: list[str], unique_q: list[str]) -> float:
    needed = set(unique_q)
    if not needed:
        return 0.0
    if not needed.issubset(doc_tokens):
        return 0.0
    if len(needed) == 1:
        return 1.0

    counts: dict[str, int] = defaultdict(int)
    have = 0
    left = 0
    best_span = len(doc_tokens)
    for right, tok in enumerate(doc_tokens):
        if tok in needed:
            counts[tok] += 1
            if counts[tok] == 1:
                have += 1
        while have == len(needed):
            span = right - left + 1
            if span < best_span:
                best_span = span
            ltok = doc_tokens[left]
            if ltok in needed:
                counts[ltok] -= 1
                if counts[ltok] == 0:
                    have -= 1
            left += 1
    return len(needed) / best_span


def search_rerank(
    docs: list[dict[str, Any]],
    query: str,
    top_k: int | None = None,
    candidates: int = 20,
) -> list[dict[str, Any]]:
    if not docs or (top_k is not None and top_k <= 0) or candidates <= 0:
        return []
    q_tokens = tokenize(query)
    if not q_tokens:
        return []

    cands = search_hybrid(docs, query, top_k=candidates)
    if not cands:
        return []

    unique_q = list(dict.fromkeys(q_tokens))
    phrase_needle = f" {' '.join(q_tokens)} "
    max_rrf = max(c["score"] for c in cands)

    reranked: list[dict[str, Any]] = []
    for item in cands:
        d_tokens = tokenize(item["text"])
        d_set = set(d_tokens)
        norm_rrf = item["score"] / max_rrf if max_rrf > 0.0 else 0.0
        coverage = sum(1 for t in unique_q if t in d_set) / len(unique_q)
        exact_phrase = 1.0 if phrase_needle in f" {' '.join(d_tokens)} " else 0.0
        proximity = _min_span_proximity(d_tokens, unique_q)
        final_score = (
            0.35 * norm_rrf
            + 0.30 * coverage
            + 0.25 * exact_phrase
            + 0.10 * proximity
        )
        reranked.append(
            {
                "id": item["id"],
                "score": final_score,
                "signals": {
                    "rrf": item["score"],
                    "coverage": coverage,
                    "exact_phrase": exact_phrase,
                    "proximity": proximity,
                },
                "text": item["text"],
                "metadata": item["metadata"],
            }
        )

    reranked.sort(key=lambda item: (-item["score"], item["id"]))
    if top_k is not None:
        reranked = reranked[:top_k]
    return reranked


# --------------------------------------------------------------------------- #
# Stage 8: Semantic Query Cache Simulator
# --------------------------------------------------------------------------- #
def _query_feature_vec(query: str) -> dict[str, float]:
    tokens = tokenize(query)
    feats: Counter[str] = Counter()
    for tok in tokens:
        feats[f"w:{tok}"] += 1.0
    norm_text = " ".join(tokens)
    if len(norm_text) >= 3:
        for i in range(len(norm_text) - 2):
            feats[f"c:{norm_text[i : i + 3]}"] += 1.0
    return _normalize_vector(dict(feats))


def simulate_cache(events: list[dict[str, Any]], threshold: float, ttl: float) -> list[dict[str, Any]]:
    if not (0.0 <= threshold <= 1.0):
        raise ValueError(f"--threshold must be in [0, 1], got {threshold}")
    if ttl < 0:
        raise ValueError(f"--ttl must be >= 0, got {ttl}")

    entries: list[tuple[float, str, Any, dict[str, float]]] = []
    results: list[dict[str, Any]] = []

    for ev in events:
        ts = float(ev["ts"])
        query = str(ev["query"])
        answer = ev.get("answer")
        vec = _query_feature_vec(query)

        # Keep only unexpired entries
        entries = [entry for entry in entries if ts - entry[0] <= ttl]

        best_entry = None
        best_sim = 0.0
        for entry in entries:
            sim = _cosine_dot(vec, entry[3])
            if best_entry is None or sim > best_sim:
                best_sim = sim
                best_entry = entry

        if best_entry is not None and best_sim >= threshold:
            results.append(
                {
                    "event": "HIT",
                    "query": query,
                    "matched_query": best_entry[1],
                    "similarity": best_sim,
                    "answer": best_entry[2],
                }
            )
        else:
            entries.append((ts, query, answer, vec))
            results.append(
                {
                    "event": "MISS",
                    "query": query,
                    "matched_query": None,
                    "similarity": best_sim if best_entry is not None else 0.0,
                    "answer": answer,
                }
            )

    return results


# --------------------------------------------------------------------------- #
# Stage 9: Evaluation Harness & Grounded Citation Builder
# --------------------------------------------------------------------------- #
def evaluate_retrieval(
    docs: list[dict[str, Any]],
    evalset: list[dict[str, Any]],
    top_k: int,
    mode: str = "hybrid",
) -> dict[str, Any]:
    if top_k <= 0:
        raise ValueError(f"--top-k must be > 0, got {top_k}")

    dispatch = {
        "bm25": search_bm25,
        "tfidf": search_tfidf,
        "hybrid": search_hybrid,
        "rerank": search_rerank,
    }
    if mode not in dispatch:
        raise ValueError(f"Unknown --mode {mode!r}; expected one of {sorted(dispatch)}")
    search_fn = dispatch[mode]

    per_query: list[dict[str, Any]] = []
    for item in evalset:
        query = str(item["query"])
        relevant_ids = {str(rid) for rid in item.get("relevant_ids", [])}
        results = search_fn(docs, query, top_k=top_k)
        retrieved_ids = [r["id"] for r in results]
        found_set = set(retrieved_ids) & relevant_ids
        recall = len(found_set) / len(relevant_ids) if relevant_ids else 0.0
        hit = bool(found_set)
        rr = 0.0
        for rank, rid in enumerate(retrieved_ids, start=1):
            if rid in relevant_ids:
                rr = 1.0 / rank
                break
        citations = [f"[{rid}]" for rid in retrieved_ids]
        per_query.append(
            {
                "query": query,
                "retrieved_ids": retrieved_ids,
                "recall": recall,
                "hit": hit,
                "rr": rr,
                "citations": citations,
            }
        )

    count = len(per_query)
    recall_at_k = sum(q["recall"] for q in per_query) / count if count else 0.0
    hit_rate_at_k = sum(1.0 for q in per_query if q["hit"]) / count if count else 0.0
    mrr = sum(q["rr"] for q in per_query) / count if count else 0.0

    return {
        "mode": mode,
        "top_k": top_k,
        "count": count,
        "recall_at_k": recall_at_k,
        "hit_rate_at_k": hit_rate_at_k,
        "mrr": mrr,
        "per_query": per_query,
    }


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m app.main", description="Pure-Python RAG Engine")
    sub = parser.add_subparsers(dest="command", required=True)

    p_chunk = sub.add_parser("chunk", help="Sliding-window character chunker")
    p_chunk.add_argument("file")
    p_chunk.add_argument("--doc-id", required=True)
    p_chunk.add_argument("--size", type=int, required=True)
    p_chunk.add_argument("--overlap", type=int, required=True)

    p_md = sub.add_parser("chunk-md", help="Heading- and paragraph-aware Markdown chunker")
    p_md.add_argument("file")
    p_md.add_argument("--doc-id", required=True)
    p_md.add_argument("--max-chars", type=int, required=True)

    p_bm25 = sub.add_parser("bm25", help="Okapi BM25 lexical search")
    p_bm25.add_argument("corpus")
    p_bm25.add_argument("query")
    p_bm25.add_argument("--top-k", type=int, required=True)
    p_bm25.add_argument("--k1", type=float, default=1.5)
    p_bm25.add_argument("--b", type=float, default=0.75)
    p_bm25.add_argument("--filter", action="append", default=[])

    p_tfidf = sub.add_parser("tfidf", help="Sparse TF-IDF cosine-similarity search")
    p_tfidf.add_argument("corpus")
    p_tfidf.add_argument("query")
    p_tfidf.add_argument("--top-k", type=int, required=True)
    p_tfidf.add_argument("--filter", action="append", default=[])

    p_hybrid = sub.add_parser("hybrid", help="Reciprocal Rank Fusion hybrid search")
    p_hybrid.add_argument("corpus")
    p_hybrid.add_argument("query")
    p_hybrid.add_argument("--top-k", type=int, required=True)
    p_hybrid.add_argument("--rrf-k", type=int, default=60)
    p_hybrid.add_argument("--filter", action="append", default=[])

    p_rerank = sub.add_parser("rerank", help="Deterministic cross-feature reranker")
    p_rerank.add_argument("corpus")
    p_rerank.add_argument("query")
    p_rerank.add_argument("--top-k", type=int, required=True)
    p_rerank.add_argument("--candidates", type=int, default=20)
    p_rerank.add_argument("--filter", action="append", default=[])

    p_cache = sub.add_parser("cache-sim", help="Semantic query cache simulator")
    p_cache.add_argument("queries")
    p_cache.add_argument("--threshold", type=float, required=True)
    p_cache.add_argument("--ttl", type=float, required=True)

    p_eval = sub.add_parser("eval", help="Retrieval evaluation and grounded citations")
    p_eval.add_argument("corpus")
    p_eval.add_argument("evalset")
    p_eval.add_argument("--top-k", type=int, required=True)
    p_eval.add_argument("--mode", choices=["hybrid", "bm25", "tfidf", "rerank"], default="hybrid")

    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "chunk":
            text = read_text_file(args.file)
            out: Any = sliding_chunk(text, args.doc_id, args.size, args.overlap)
        elif args.command == "chunk-md":
            text = read_text_file(args.file)
            out = markdown_chunk(text, args.doc_id, args.max_chars)
        elif args.command == "bm25":
            docs = filter_docs(load_corpus(args.corpus), parse_filters(args.filter))
            out = search_bm25(docs, args.query, top_k=args.top_k, k1=args.k1, b=args.b)
        elif args.command == "tfidf":
            docs = filter_docs(load_corpus(args.corpus), parse_filters(args.filter))
            out = search_tfidf(docs, args.query, top_k=args.top_k)
        elif args.command == "hybrid":
            docs = filter_docs(load_corpus(args.corpus), parse_filters(args.filter))
            out = search_hybrid(docs, args.query, top_k=args.top_k, rrf_k=args.rrf_k)
        elif args.command == "rerank":
            docs = filter_docs(load_corpus(args.corpus), parse_filters(args.filter))
            out = search_rerank(docs, args.query, top_k=args.top_k, candidates=args.candidates)
        elif args.command == "cache-sim":
            events = load_jsonl(args.queries)
            out = simulate_cache(events, args.threshold, args.ttl)
        elif args.command == "eval":
            docs = load_corpus(args.corpus)
            evalset = load_jsonl(args.evalset)
            out = evaluate_retrieval(docs, evalset, top_k=args.top_k, mode=args.mode)
        else:
            parser.error(f"Unknown command: {args.command}")
            return
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(2)

    print(json.dumps(out))


if __name__ == "__main__":
    main()
