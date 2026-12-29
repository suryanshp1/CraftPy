"""Helpers shared by the RAG Engine stage tests."""

from __future__ import annotations

from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import re

from harness import check, fail, run_program

TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


def run_ok(*args: object, input: str | bytes | None = None):
    res = run_program(*args, input=input)
    if res.returncode != 0:
        fail(
            f"Expected exit code 0 when running {list(map(str, args))}, got {res.returncode}.",
            res.logs,
        )
    return res


def run_expect_fail(*args: object, input: str | bytes | None = None):
    res = run_program(*args, input=input)
    if res.returncode == 0:
        fail(
            f"Expected non-zero exit code for invalid args {list(map(str, args))}, got 0.",
            res.logs,
        )
    return res


def parse_json_output(stdout: str, logs: str | None = None):
    text = stdout.strip()
    check(bool(text), "Expected JSON output on stdout, got empty output.", logs)
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        fail(f"Output is not valid JSON ({exc}). Output was: {stdout!r}", logs)


def write_text(directory: str | Path, name: str, content: str) -> Path:
    path = Path(directory) / name
    path.write_text(content, encoding="utf-8")
    return path


def write_jsonl(directory: str | Path, name: str, rows: list[dict]) -> Path:
    path = Path(directory) / name
    body = "\n".join(json.dumps(r) for r in rows) + "\n"
    path.write_text(body, encoding="utf-8")
    return path


def expect_close(actual: float, expected: float, what: str, logs: str | None = None, tol: float = 1e-6) -> None:
    check(isinstance(actual, (int, float)) and not isinstance(actual, bool), f"Expected number for {what}, got {actual!r}.", logs)
    if not math.isclose(float(actual), float(expected), rel_tol=tol, abs_tol=tol):
        fail(f"Unexpected {what}.\n  expected: {expected:.8f}\n  received: {float(actual):.8f}", logs)


def ref_bm25(docs: list[dict], query: str, k1: float = 1.5, b: float = 0.75) -> list[dict]:
    n = len(docs)
    q_tokens = tokenize(query)
    if n == 0 or not q_tokens:
        return []
    postings: dict[str, list[tuple[int, int]]] = defaultdict(list)
    doc_lens = []
    for i, doc in enumerate(docs):
        toks = tokenize(doc["text"])
        doc_lens.append(len(toks))
        for term, cnt in Counter(toks).items():
            postings[term].append((i, cnt))
    avgdl = sum(doc_lens) / n
    if avgdl == 0:
        return []
    scores: dict[int, float] = defaultdict(float)
    for term in q_tokens:
        plist = postings.get(term)
        if not plist:
            continue
        df = len(plist)
        idf = math.log(1.0 + (n - df + 0.5) / (df + 0.5))
        for i, tf in plist:
            denom = tf + k1 * (1.0 - b + b * (doc_lens[i] / avgdl))
            scores[i] += idf * (tf * (k1 + 1.0)) / denom
    ranked = sorted(
        ((s, docs[i]) for i, s in scores.items() if s > 0.0),
        key=lambda x: (-x[0], x[1]["id"]),
    )
    return [{"id": d["id"], "score": s, "text": d["text"], "metadata": d.get("metadata", {})} for s, d in ranked]


def _l2_norm(vec: dict[str, float]) -> dict[str, float]:
    n = math.sqrt(sum(v * v for v in vec.values()))
    return {} if n == 0.0 else {k: v / n for k, v in vec.items()}


def _dot(a: dict[str, float], b: dict[str, float]) -> float:
    return sum(v * b[k] for k, v in a.items() if k in b)


def ref_tfidf(docs: list[dict], query: str) -> list[dict]:
    n = len(docs)
    q_tokens = tokenize(query)
    if n == 0 or not q_tokens:
        return []
    doc_tfs = [Counter(tokenize(d["text"])) for d in docs]
    df: Counter[str] = Counter()
    for tf in doc_tfs:
        for term in tf:
            df[term] += 1
    idf = {t: math.log((1.0 + n) / (1.0 + c)) + 1.0 for t, c in df.items()}
    q_vec = _l2_norm({t: (1.0 + math.log(c)) * idf[t] for t, c in Counter(q_tokens).items() if t in idf})
    if not q_vec:
        return []
    out = []
    for doc, tf in zip(docs, doc_tfs):
        if not tf:
            continue
        d_vec = _l2_norm({t: (1.0 + math.log(c)) * idf[t] for t, c in tf.items()})
        sim = _dot(q_vec, d_vec)
        if sim > 0.0:
            out.append((sim, doc))
    out.sort(key=lambda x: (-x[0], x[1]["id"]))
    return [{"id": d["id"], "score": s, "text": d["text"], "metadata": d.get("metadata", {})} for s, d in out]


def ref_query_vec(query: str) -> dict[str, float]:
    tokens = tokenize(query)
    feats: Counter[str] = Counter()
    for tok in tokens:
        feats[f"w:{tok}"] += 1.0
    norm_text = " ".join(tokens)
    if len(norm_text) >= 3:
        for i in range(len(norm_text) - 2):
            feats[f"c:{norm_text[i : i + 3]}"] += 1.0
    return _l2_norm(dict(feats))
