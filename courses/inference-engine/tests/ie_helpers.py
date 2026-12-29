"""Shared helpers for the Inference Engine stage tests (pure Python stdlib only)."""

from __future__ import annotations

import json
import math
import random
import struct
from pathlib import Path

from harness import check, fail, run_program


def run_ok(*args: object, timeout: float = 15):
    res = run_program(*args, timeout=timeout)
    if res.returncode != 0:
        fail(
            f"Expected exit code 0 when running {list(map(str, args))}, got {res.returncode}.",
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


def assert_allclose(actual, expected, tol: float = 1e-4, what: str = "value", logs: str | None = None) -> None:
    """Recursively compare nested float lists/dicts with math.isclose."""
    if isinstance(expected, list):
        check(isinstance(actual, list), f"{what}: expected list, got {type(actual).__name__}.", logs)
        check(
            len(actual) == len(expected),
            f"{what}: expected length {len(expected)}, got {len(actual)}.",
            logs,
        )
        for i, (a, e) in enumerate(zip(actual, expected)):
            assert_allclose(a, e, tol=tol, what=f"{what}[{i}]", logs=logs)
    elif isinstance(expected, (int, float)):
        check(
            isinstance(actual, (int, float)) and not isinstance(actual, bool),
            f"{what}: expected number, got {actual!r}.",
            logs,
        )
        check(
            math.isfinite(actual),
            f"{what}: expected finite float, got {actual!r}.",
            logs,
        )
        if not math.isclose(actual, expected, rel_tol=tol, abs_tol=tol):
            fail(
                f"{what}: mismatch (expected {expected:.8f}, got {actual:.8f}, diff={abs(actual - expected):.3e}, tol={tol}).",
                logs,
            )
    else:
        check(actual == expected, f"{what}: expected {expected!r}, got {actual!r}.", logs)


# --------------------------------------------------------------------------- #
# Safetensors binary writer (real spec: u64 LE len + JSON header + raw bytes)
# --------------------------------------------------------------------------- #
def _flatten(tensor) -> list[float]:
    if not isinstance(tensor, list):
        return [float(tensor)]
    out: list[float] = []
    for item in tensor:
        out.extend(_flatten(item))
    return out


def _shape(tensor) -> list[int]:
    if not isinstance(tensor, list):
        return []
    if not tensor:
        return [0]
    return [len(tensor)] + _shape(tensor[0])


def _f32_round(x: float) -> float:
    """Round Python float to exact IEEE-754 float32 precision."""
    return struct.unpack("<f", struct.pack("<f", x))[0]


def write_safetensors(
    path: Path,
    tensors: dict[str, tuple[str, list[int], bytes]],
    metadata: dict[str, str] | None = None,
) -> Path:
    """Write a spec-compliant .safetensors file with 8-byte aligned JSON header."""
    header: dict = {}
    if metadata is not None:
        header["__metadata__"] = {str(k): str(v) for k, v in metadata.items()}
    buf = bytearray()
    for name in sorted(tensors.keys()):
        dtype, shape, raw = tensors[name]
        begin = len(buf)
        buf.extend(raw)
        end = len(buf)
        header[name] = {"dtype": dtype, "shape": list(shape), "data_offsets": [begin, end]}
    header_json = json.dumps(header, separators=(",", ":")).encode("utf-8")
    pad = (8 - (len(header_json) % 8)) % 8
    header_json += b" " * pad
    path.write_bytes(struct.pack("<Q", len(header_json)) + header_json + bytes(buf))
    return path


def pack_f32_tensor(nested) -> tuple[str, list[int], bytes]:
    shape = _shape(nested)
    flat = _flatten(nested)
    raw = struct.pack(f"<{len(flat)}f", *flat) if flat else b""
    return ("F32", shape, raw)


def write_f32_safetensors(path: Path, tensors: dict, metadata: dict[str, str] | None = None) -> Path:
    packed = {name: pack_f32_tensor(val) for name, val in tensors.items()}
    return write_safetensors(path, packed, metadata=metadata)


# --------------------------------------------------------------------------- #
# Deterministic toy GPT-2 model generator (returns exact F32-rounded tensors)
# --------------------------------------------------------------------------- #
def _rand_vec(rng: random.Random, n: int, scale: float = 0.5) -> list[float]:
    return [_f32_round(rng.uniform(-scale, scale)) for _ in range(n)]


def _rand_mat(rng: random.Random, rows: int, cols: int, scale: float = 0.4) -> list[list[float]]:
    return [_rand_vec(rng, cols, scale=scale) for _ in range(rows)]


def build_tiny_gpt2(
    path: Path,
    seed: int = 42,
    vocab_size: int = 16,
    n_positions: int = 16,
    n_embd: int = 8,
    n_head: int = 2,
    n_layer: int = 2,
    eps: float = 1e-5,
) -> tuple[Path, dict, dict]:
    """Create a real non-trivial random GPT-2 .safetensors file."""
    rng = random.Random(seed)
    tensors: dict = {
        "wte.weight": _rand_mat(rng, vocab_size, n_embd, scale=0.6),
        "wpe.weight": _rand_mat(rng, n_positions, n_embd, scale=0.3),
    }
    for i in range(n_layer):
        p = f"h.{i}."
        tensors[p + "ln_1.weight"] = [_f32_round(rng.uniform(0.7, 1.3)) for _ in range(n_embd)]
        tensors[p + "ln_1.bias"] = _rand_vec(rng, n_embd, scale=0.1)
        tensors[p + "attn.c_attn.weight"] = _rand_mat(rng, n_embd, 3 * n_embd, scale=0.35)
        tensors[p + "attn.c_attn.bias"] = _rand_vec(rng, 3 * n_embd, scale=0.1)
        tensors[p + "attn.c_proj.weight"] = _rand_mat(rng, n_embd, n_embd, scale=0.35)
        tensors[p + "attn.c_proj.bias"] = _rand_vec(rng, n_embd, scale=0.1)
        tensors[p + "ln_2.weight"] = [_f32_round(rng.uniform(0.7, 1.3)) for _ in range(n_embd)]
        tensors[p + "ln_2.bias"] = _rand_vec(rng, n_embd, scale=0.1)
        tensors[p + "mlp.c_fc.weight"] = _rand_mat(rng, n_embd, 4 * n_embd, scale=0.3)
        tensors[p + "mlp.c_fc.bias"] = _rand_vec(rng, 4 * n_embd, scale=0.1)
        tensors[p + "mlp.c_proj.weight"] = _rand_mat(rng, 4 * n_embd, n_embd, scale=0.3)
        tensors[p + "mlp.c_proj.bias"] = _rand_vec(rng, n_embd, scale=0.1)
    tensors["ln_f.weight"] = [_f32_round(rng.uniform(0.7, 1.3)) for _ in range(n_embd)]
    tensors["ln_f.bias"] = _rand_vec(rng, n_embd, scale=0.1)

    metadata = {
        "n_layer": str(n_layer),
        "n_head": str(n_head),
        "n_embd": str(n_embd),
        "n_positions": str(n_positions),
        "vocab_size": str(vocab_size),
        "eps": str(eps),
    }
    write_f32_safetensors(path, tensors, metadata=metadata)
    return path, metadata, tensors


def build_story_gpt2(model_path: Path, vocab_path: Path) -> tuple[Path, Path, dict]:
    """Build a tiny 2-layer GPT-2 model whose MLP encodes deterministic story transitions.

    Transitions learned in the weights:
      the -> cat -> sat -> on -> mat -> . -> <eos>
      once -> upon -> a -> time -> .
    """
    vocab = {
        "<unk>": 0,
        "<eos>": 1,
        "the": 2,
        "cat": 3,
        "sat": 4,
        "on": 5,
        "mat": 6,
        ".": 7,
        "once": 8,
        "upon": 9,
        "a": 10,
        "time": 11,
    }
    v = len(vocab)
    d = v
    n_head = 2
    n_layer = 1
    n_positions = 16

    def zeros(r, c):
        return [[0.0] * c for _ in range(r)]

    # One-hot token embeddings (scaled up so LayerNorm keeps argmax crisp)
    wte = [[4.0 if i == j else 0.0 for j in range(d)] for i in range(v)]
    wpe = zeros(n_positions, d)

    # Bigram transition matrix placed in MLP: token i -> strongly excite token next[i]
    transitions = {
        vocab["the"]: vocab["cat"],
        vocab["cat"]: vocab["sat"],
        vocab["sat"]: vocab["on"],
        vocab["on"]: vocab["mat"],
        vocab["mat"]: vocab["."],
        vocab["."]: vocab["<eos>"],
        vocab["<eos>"]: vocab["<eos>"],
        vocab["once"]: vocab["upon"],
        vocab["upon"]: vocab["a"],
        vocab["a"]: vocab["time"],
        vocab["time"]: vocab["."],
    }

    c_fc_w = zeros(d, 4 * d)
    c_proj_w = zeros(4 * d, d)
    for src, dst in transitions.items():
        # Copy dimension src into hidden channel src, then project strongly onto dst
        c_fc_w[src][src] = 2.0
        c_proj_w[src][dst] = 10.0

    tensors = {
        "wte.weight": wte,
        "wpe.weight": wpe,
        "h.0.ln_1.weight": [1.0] * d,
        "h.0.ln_1.bias": [0.0] * d,
        "h.0.attn.c_attn.weight": zeros(d, 3 * d),
        "h.0.attn.c_attn.bias": [0.0] * (3 * d),
        "h.0.attn.c_proj.weight": zeros(d, d),
        "h.0.attn.c_proj.bias": [0.0] * d,
        "h.0.ln_2.weight": [1.0] * d,
        "h.0.ln_2.bias": [0.0] * d,
        "h.0.mlp.c_fc.weight": c_fc_w,
        "h.0.mlp.c_fc.bias": [0.0] * (4 * d),
        "h.0.mlp.c_proj.weight": c_proj_w,
        "h.0.mlp.c_proj.bias": [0.0] * d,
        "ln_f.weight": [1.0] * d,
        "ln_f.bias": [0.0] * d,
    }
    metadata = {
        "n_layer": str(n_layer),
        "n_head": str(n_head),
        "n_embd": str(d),
        "n_positions": str(n_positions),
        "vocab_size": str(v),
        "eps": "1e-5",
    }
    write_f32_safetensors(model_path, tensors, metadata=metadata)
    vocab_path.write_text(json.dumps(vocab, indent=2), encoding="utf-8")
    return model_path, vocab_path, vocab


# --------------------------------------------------------------------------- #
# Independent reference math for test verification
# --------------------------------------------------------------------------- #
def ref_matmul(a, b):
    k = len(a[0])
    n = len(b[0])
    return [[sum(row[i] * b[i][j] for i in range(k)) for j in range(n)] for row in a]


def ref_add_bias(x, b):
    return [[v + bi for v, bi in zip(row, b)] for row in x]


def ref_add_2d(a, b):
    return [[x + y for x, y in zip(ra, rb)] for ra, rb in zip(a, b)]


def ref_softmax(xs):
    m = max(xs)
    es = [math.exp(x - m) for x in xs]
    s = sum(es)
    return [e / s for e in es]


def ref_gelu(x):
    c = math.sqrt(2.0 / math.pi)
    return [[0.5 * v * (1.0 + math.tanh(c * (v + 0.044715 * v * v * v))) for v in row] for row in x]


def ref_layer_norm(x, w, b, eps=1e-5):
    out = []
    for row in x:
        n = len(row)
        mean = sum(row) / n
        var = sum((v - mean) ** 2 for v in row) / n
        inv = 1.0 / math.sqrt(var + eps)
        out.append([((v - mean) * inv) * wi + bi for v, wi, bi in zip(row, w, b)])
    return out


def ref_causal_attn(q, k, v):
    t = len(q)
    dk = len(q[0])
    dv = len(v[0])
    scale = 1.0 / math.sqrt(dk)
    out = []
    for i in range(t):
        scores = [sum(q[i][d] * k[j][d] for d in range(dk)) * scale for j in range(i + 1)]
        w = ref_softmax(scores)
        out.append([sum(w[j] * v[j][d] for j in range(i + 1)) for d in range(dv)])
    return out


def ref_mha(x, n_head, c_attn_w, c_attn_b, c_proj_w, c_proj_b):
    t = len(x)
    d = len(x[0])
    dk = d // n_head
    qkv = ref_add_bias(ref_matmul(x, c_attn_w), c_attn_b)
    q = [r[:d] for r in qkv]
    k = [r[d : 2 * d] for r in qkv]
    v = [r[2 * d :] for r in qkv]
    heads = [
        ref_causal_attn(
            [r[h * dk : (h + 1) * dk] for r in q],
            [r[h * dk : (h + 1) * dk] for r in k],
            [r[h * dk : (h + 1) * dk] for r in v],
        )
        for h in range(n_head)
    ]
    concat = [sum((heads[h][i] for h in range(n_head)), []) for i in range(t)]
    return ref_add_bias(ref_matmul(concat, c_proj_w), c_proj_b)


def ref_block(x, w, n_head, eps=1e-5):
    h1 = ref_layer_norm(x, w["ln_1.weight"], w["ln_1.bias"], eps)
    a = ref_mha(
        h1,
        n_head,
        w["attn.c_attn.weight"],
        w["attn.c_attn.bias"],
        w["attn.c_proj.weight"],
        w["attn.c_proj.bias"],
    )
    x = ref_add_2d(x, a)
    h2 = ref_layer_norm(x, w["ln_2.weight"], w["ln_2.bias"], eps)
    fc = ref_add_bias(ref_matmul(h2, w["mlp.c_fc.weight"]), w["mlp.c_fc.bias"])
    m = ref_add_bias(ref_matmul(ref_gelu(fc), w["mlp.c_proj.weight"]), w["mlp.c_proj.bias"])
    return ref_add_2d(x, m)


def ref_gpt2_logits(token_ids, metadata, tensors):
    n_layer = int(metadata["n_layer"])
    n_head = int(metadata["n_head"])
    eps = float(metadata.get("eps", 1e-5))
    wte = tensors["wte.weight"]
    wpe = tensors["wpe.weight"]
    x = [[a + b for a, b in zip(wte[tid], wpe[pos])] for pos, tid in enumerate(token_ids)]
    for i in range(n_layer):
        p = f"h.{i}."
        w = {k[len(p) :]: v for k, v in tensors.items() if k.startswith(p)}
        x = ref_block(x, w, n_head, eps)
    x = ref_layer_norm(x, tensors["ln_f.weight"], tensors["ln_f.bias"], eps)
    return [[sum(r[d] * e[d] for d in range(len(r))) for e in wte] for r in x]


def ref_greedy(prompt_ids, steps, metadata, tensors):
    ids = list(prompt_ids)
    for _ in range(steps):
        logits = ref_gpt2_logits(ids, metadata, tensors)[-1]
        ids.append(max(range(len(logits)), key=lambda i: logits[i]))
    return ids


def ref_sample(prompt_ids, steps, temp, top_k, seed, metadata, tensors):
    rng = random.Random(seed)
    ids = list(prompt_ids)
    for _ in range(steps):
        logits = ref_gpt2_logits(ids, metadata, tensors)[-1]
        if temp <= 0.0:
            ids.append(max(range(len(logits)), key=lambda i: logits[i]))
            continue
        scaled = [v / temp for v in logits]
        if 0 < top_k < len(scaled):
            indices = sorted(range(len(scaled)), key=lambda i: (-scaled[i], i))[:top_k]
        else:
            indices = list(range(len(scaled)))
        probs = ref_softmax([scaled[i] for i in indices])
        u = rng.random()
        cdf = 0.0
        chosen = indices[-1]
        for idx, p in zip(indices, probs):
            cdf += p
            if u <= cdf:
                chosen = idx
                break
        ids.append(chosen)
    return ids
