"""Reference solution for Build your own Inference Engine (all 11 stages, stdlib only)."""

from __future__ import annotations

import argparse
import json
import math
import random
import struct
import sys

DTYPE_INFO = {
    "F32": ("<f", 4),
    "F64": ("<d", 8),
    "I32": ("<i", 4),
    "I64": ("<q", 8),
    "U8": ("<B", 1),
    "I8": ("<b", 1),
    "BOOL": ("<?", 1),
    "F16": (None, 2),
    "BF16": (None, 2),
}


# --------------------------------------------------------------------------- #
# Stage 1: Safetensors parser
# --------------------------------------------------------------------------- #
def parse_safetensors_header(path: str) -> tuple[dict, dict, int]:
    """Return (metadata, tensors_header, data_start_offset)."""
    with open(path, "rb") as f:
        len_bytes = f.read(8)
        if len(len_bytes) != 8:
            raise ValueError("Truncated safetensors file: missing 8-byte header length.")
        (header_len,) = struct.unpack("<Q", len_bytes)
        header_bytes = f.read(header_len)
        if len(header_bytes) != header_len:
            raise ValueError("Truncated safetensors file: incomplete JSON header.")
        header = json.loads(header_bytes.decode("utf-8"))
    metadata = dict(header.pop("__metadata__", {}))
    return metadata, header, 8 + header_len


def _reshape(flat: list[float], shape: list[int]):
    if not shape:
        return flat[0]
    if len(shape) == 1:
        return flat
    stride = 1
    for dim in shape[1:]:
        stride *= dim
    return [_reshape(flat[i * stride : (i + 1) * stride], shape[1:]) for i in range(shape[0])]


def load_safetensors(path: str) -> tuple[dict, dict]:
    """Load metadata and all F32 tensors from a .safetensors file."""
    metadata, header, data_start = parse_safetensors_header(path)
    tensors: dict = {}
    with open(path, "rb") as f:
        f.seek(0, 2)
        file_size = f.tell()
        data_size = file_size - data_start
        for name, info in header.items():
            dtype = info["dtype"]
            shape = info["shape"]
            begin, end = info["data_offsets"]
            if begin < 0 or end < begin or end > data_size:
                raise ValueError(f"Tensor {name!r} has out-of-bounds offsets [{begin}, {end}].")
            if dtype != "F32":
                raise ValueError(f"Unsupported dtype {dtype!r} for tensor {name!r}; expected F32.")
            num_elems = 1
            for d in shape:
                num_elems *= d
            expected_bytes = num_elems * 4
            if end - begin != expected_bytes:
                raise ValueError(
                    f"Tensor {name!r} size mismatch: expected {expected_bytes} bytes, got {end - begin}."
                )
            f.seek(data_start + begin)
            raw = f.read(expected_bytes)
            flat = list(struct.unpack(f"<{num_elems}f", raw)) if num_elems else []
            tensors[name] = _reshape(flat, shape)
    return metadata, tensors


def cmd_inspect(path: str) -> dict:
    _meta, header, _data_start = parse_safetensors_header(path)
    return {
        name: {"dtype": info["dtype"], "shape": info["shape"]}
        for name, info in sorted(header.items())
    }


# --------------------------------------------------------------------------- #
# Basic math helpers (pure Python, no NumPy)
# --------------------------------------------------------------------------- #
def matmul(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    """Multiply matrix a [M, K] by b [K, N] -> [M, N]."""
    m = len(a)
    k = len(a[0]) if m else 0
    n = len(b[0]) if b else 0
    if len(b) != k:
        raise ValueError(f"Shape mismatch in matmul: [{m}, {k}] @ [{len(b)}, {n}].")
    bt = [[b[r][c] for r in range(k)] for c in range(n)]
    return [[sum(row[i] * col[i] for i in range(k)) for col in bt] for row in a]


def add_bias(x: list[list[float]], b: list[float]) -> list[list[float]]:
    return [[v + bi for v, bi in zip(row, b)] for row in x]


def add_2d(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    return [[x + y for x, y in zip(ra, rb)] for ra, rb in zip(a, b)]


def softmax(scores: list[float]) -> list[float]:
    if not scores:
        return []
    m = max(scores)
    exps = [math.exp(s - m) for s in scores]
    total = sum(exps)
    return [e / total for e in exps]


def gelu(x: list[list[float]]) -> list[list[float]]:
    c = math.sqrt(2.0 / math.pi)
    out = []
    for row in x:
        out.append([0.5 * v * (1.0 + math.tanh(c * (v + 0.044715 * v * v * v))) for v in row])
    return out


def parse_token_ids(raw: str) -> list[int]:
    if not raw.strip():
        return []
    return [int(part.strip()) for part in raw.split(",") if part.strip() != ""]


# --------------------------------------------------------------------------- #
# Stage 2: Embeddings
# --------------------------------------------------------------------------- #
def embed_tokens(
    token_ids: list[int],
    wte: list[list[float]],
    wpe: list[list[float]],
    pos_offset: int = 0,
) -> list[list[float]]:
    vocab_size = len(wte)
    max_pos = len(wpe)
    out = []
    for i, tid in enumerate(token_ids):
        pos = pos_offset + i
        if tid < 0 or tid >= vocab_size:
            raise ValueError(f"Token ID {tid} out of range [0, {vocab_size}).")
        if pos < 0 or pos >= max_pos:
            raise ValueError(f"Position {pos} out of range [0, {max_pos}).")
        out.append([t + p for t, p in zip(wte[tid], wpe[pos])])
    return out


# --------------------------------------------------------------------------- #
# Stage 3: Single-head causal scaled dot-product attention
# --------------------------------------------------------------------------- #
def causal_attention(
    q: list[list[float]],
    k: list[list[float]],
    v: list[list[float]],
    q_offset: int = 0,
) -> list[list[float]]:
    """
    q: [T_q, d_k], k: [T_k, d_k], v: [T_k, d_v].
    Query i corresponds to absolute sequence position q_offset + i and may attend
    to keys j where j <= q_offset + i.
    """
    t_q = len(q)
    t_k = len(k)
    d_k = len(q[0]) if t_q else 0
    d_v = len(v[0]) if t_k else 0
    scale = 1.0 / math.sqrt(d_k) if d_k else 1.0
    out: list[list[float]] = []
    for i in range(t_q):
        max_j = min(q_offset + i, t_k - 1)
        qi = q[i]
        scores = [sum(qi[d] * k[j][d] for d in range(d_k)) * scale for j in range(max_j + 1)]
        weights = softmax(scores)
        row = [0.0] * d_v
        for j, w in enumerate(weights):
            vj = v[j]
            for d in range(d_v):
                row[d] += w * vj[d]
        out.append(row)
    return out


# --------------------------------------------------------------------------- #
# Stage 4: Multi-head causal attention (with optional KV cache)
# --------------------------------------------------------------------------- #
def multi_head_attention(
    x: list[list[float]],
    n_head: int,
    c_attn_w: list[list[float]],
    c_attn_b: list[float],
    c_proj_w: list[list[float]],
    c_proj_b: list[float],
    kv_cache: dict | None = None,
) -> list[list[float]]:
    t = len(x)
    d_model = len(x[0]) if t else 0
    if d_model % n_head != 0:
        raise ValueError(f"Embedding dim {d_model} not divisible by n_head {n_head}.")
    d_k = d_model // n_head

    qkv = add_bias(matmul(x, c_attn_w), c_attn_b)  # [T, 3D]
    q_all = [row[:d_model] for row in qkv]
    k_new = [row[d_model : 2 * d_model] for row in qkv]
    v_new = [row[2 * d_model :] for row in qkv]

    head_outputs: list[list[list[float]]] = []
    for h in range(n_head):
        lo, hi = h * d_k, (h + 1) * d_k
        qh = [row[lo:hi] for row in q_all]
        kh_new = [row[lo:hi] for row in k_new]
        vh_new = [row[lo:hi] for row in v_new]
        if kv_cache is not None:
            q_offset = len(kv_cache["k"][h])
            kv_cache["k"][h].extend(kh_new)
            kv_cache["v"][h].extend(vh_new)
            kh = kv_cache["k"][h]
            vh = kv_cache["v"][h]
        else:
            q_offset = 0
            kh = kh_new
            vh = vh_new
        head_outputs.append(causal_attention(qh, kh, vh, q_offset=q_offset))

    concat = []
    for i in range(t):
        row: list[float] = []
        for h in range(n_head):
            row.extend(head_outputs[h][i])
        concat.append(row)
    return add_bias(matmul(concat, c_proj_w), c_proj_b)


# --------------------------------------------------------------------------- #
# Stage 5: LayerNorm + Residual connection
# --------------------------------------------------------------------------- #
def layer_norm(
    x: list[list[float]],
    weight: list[float],
    bias: list[float],
    eps: float = 1e-5,
) -> list[list[float]]:
    out = []
    for row in x:
        n = len(row)
        mean = sum(row) / n
        var = sum((v - mean) ** 2 for v in row) / n
        inv_std = 1.0 / math.sqrt(var + eps)
        out.append([((v - mean) * inv_std) * w + b for v, w, b in zip(row, weight, bias)])
    return out


def residual_layernorm(
    x: list[list[float]],
    sublayer: list[list[float]],
    ln_w: list[float],
    ln_b: list[float],
    eps: float = 1e-5,
) -> list[list[float]]:
    return layer_norm(add_2d(x, sublayer), ln_w, ln_b, eps)


# --------------------------------------------------------------------------- #
# Stage 6: GPT-2 pre-norm Transformer block
# --------------------------------------------------------------------------- #
def transformer_block(
    x: list[list[float]],
    weights: dict,
    n_head: int,
    eps: float = 1e-5,
    kv_cache: dict | None = None,
) -> list[list[float]]:
    h1 = layer_norm(x, weights["ln_1.weight"], weights["ln_1.bias"], eps)
    attn_out = multi_head_attention(
        h1,
        n_head,
        weights["attn.c_attn.weight"],
        weights["attn.c_attn.bias"],
        weights["attn.c_proj.weight"],
        weights["attn.c_proj.bias"],
        kv_cache=kv_cache,
    )
    x = add_2d(x, attn_out)
    h2 = layer_norm(x, weights["ln_2.weight"], weights["ln_2.bias"], eps)
    fc = add_bias(matmul(h2, weights["mlp.c_fc.weight"]), weights["mlp.c_fc.bias"])
    act = gelu(fc)
    mlp_out = add_bias(matmul(act, weights["mlp.c_proj.weight"]), weights["mlp.c_proj.bias"])
    return add_2d(x, mlp_out)


# --------------------------------------------------------------------------- #
# Stage 7: Full GPT-2 forward pass -> tied lm_head logits
# --------------------------------------------------------------------------- #
def _infer_n_layer(tensors: dict) -> int:
    idx = 0
    while f"h.{idx}.ln_1.weight" in tensors:
        idx += 1
    return idx


def _layer_weights(tensors: dict, layer_idx: int) -> dict:
    prefix = f"h.{layer_idx}."
    return {k[len(prefix) :]: v for k, v in tensors.items() if k.startswith(prefix)}


def _model_config(metadata: dict, tensors: dict) -> tuple[int, int, float]:
    n_layer = int(metadata.get("n_layer", _infer_n_layer(tensors)))
    n_head = int(metadata.get("n_head", 1))
    eps = float(metadata.get("eps", 1e-5))
    return n_layer, n_head, eps


def _init_kv_cache(n_layer: int, n_head: int) -> list[dict]:
    return [
        {"k": [[] for _ in range(n_head)], "v": [[] for _ in range(n_head)]}
        for _ in range(n_layer)
    ]


def gpt2_logits(
    token_ids: list[int],
    metadata: dict,
    tensors: dict,
    kv_cache: list[dict] | None = None,
    pos_offset: int = 0,
) -> list[list[float]]:
    n_layer, n_head, eps = _model_config(metadata, tensors)
    x = embed_tokens(token_ids, tensors["wte.weight"], tensors["wpe.weight"], pos_offset=pos_offset)
    for i in range(n_layer):
        layer_cache = kv_cache[i] if kv_cache is not None else None
        x = transformer_block(x, _layer_weights(tensors, i), n_head, eps=eps, kv_cache=layer_cache)
    x = layer_norm(x, tensors["ln_f.weight"], tensors["ln_f.bias"], eps)
    # Tied embeddings: lm_head weight == wte.weight [V, D], so logits = x @ wte.weight.T
    wte = tensors["wte.weight"]
    return [[sum(row[d] * emb[d] for d in range(len(row))) for emb in wte] for row in x]


# --------------------------------------------------------------------------- #
# Stage 8: Greedy decode
# --------------------------------------------------------------------------- #
def argmax(values: list[float]) -> int:
    return max(range(len(values)), key=lambda i: values[i])


def greedy_decode(
    prompt_ids: list[int],
    steps: int,
    metadata: dict,
    tensors: dict,
) -> list[int]:
    ids = list(prompt_ids)
    for _ in range(steps):
        logits = gpt2_logits(ids, metadata, tensors)
        ids.append(argmax(logits[-1]))
    return ids


# --------------------------------------------------------------------------- #
# Stage 9: Temperature + Top-K sampling (seeded inverse-CDF)
# --------------------------------------------------------------------------- #
def sample_next_token(
    logits: list[float],
    temp: float,
    top_k: int,
    rng: random.Random,
) -> int:
    if temp <= 0.0:
        return argmax(logits)
    scaled = [v / temp for v in logits]
    if 0 < top_k < len(scaled):
        indices = sorted(range(len(scaled)), key=lambda i: (-scaled[i], i))[:top_k]
    else:
        indices = list(range(len(scaled)))
    probs = softmax([scaled[i] for i in indices])
    u = rng.random()
    cdf = 0.0
    for idx, p in zip(indices, probs):
        cdf += p
        if u <= cdf:
            return idx
    return indices[-1]


def sample_decode(
    prompt_ids: list[int],
    steps: int,
    temp: float,
    top_k: int,
    seed: int,
    metadata: dict,
    tensors: dict,
) -> list[int]:
    rng = random.Random(seed)
    ids = list(prompt_ids)
    for _ in range(steps):
        logits = gpt2_logits(ids, metadata, tensors)
        ids.append(sample_next_token(logits[-1], temp, top_k, rng))
    return ids


# --------------------------------------------------------------------------- #
# Stage 10: KV-cached decode
# --------------------------------------------------------------------------- #
def kv_cache_decode(
    prompt_ids: list[int],
    steps: int,
    metadata: dict,
    tensors: dict,
) -> tuple[list[int], list[int], int]:
    n_layer, n_head, _eps = _model_config(metadata, tensors)
    cache = _init_kv_cache(n_layer, n_head)
    ids = list(prompt_ids)
    decode_steps = 0
    if steps > 0:
        # Prefill: process entire prompt once.
        logits = gpt2_logits(prompt_ids, metadata, tensors, kv_cache=cache, pos_offset=0)
        next_id = argmax(logits[-1])
        ids.append(next_id)
        # Decode: process only 1 new token per step, reusing cached K/V.
        for _ in range(steps - 1):
            pos = len(ids) - 1
            logits = gpt2_logits([ids[-1]], metadata, tensors, kv_cache=cache, pos_offset=pos)
            ids.append(argmax(logits[-1]))
            decode_steps += 1
    cache_lengths = [len(layer["k"][0]) for layer in cache]
    return ids, cache_lengths, decode_steps


# --------------------------------------------------------------------------- #
# Stage 11: End-to-end GPT-2 text generation
# --------------------------------------------------------------------------- #
def generate_text(
    model_path: str,
    vocab_path: str,
    prompt: str,
    steps: int,
) -> dict:
    metadata, tensors = load_safetensors(model_path)
    with open(vocab_path, "r", encoding="utf-8") as f:
        vocab: dict[str, int] = json.load(f)
    id_to_token = {v: k for k, v in vocab.items()}
    unk_id = vocab.get("<unk>", 0)
    prompt_tokens = prompt.lower().split()
    prompt_ids = [vocab.get(tok, unk_id) for tok in prompt_tokens]
    full_ids, _cache_lengths, _decode_steps = kv_cache_decode(prompt_ids, steps, metadata, tensors)
    generated_ids = full_ids[len(prompt_ids) :]
    text = " ".join(id_to_token.get(i, "<unk>") for i in full_ids)
    return {
        "prompt": prompt,
        "prompt_ids": prompt_ids,
        "generated_ids": generated_ids,
        "text": text,
    }


# --------------------------------------------------------------------------- #
# CLI entry point
# --------------------------------------------------------------------------- #
def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m app.main")
    sub = parser.add_subparsers(dest="command", required=True)

    p_inspect = sub.add_parser("inspect")
    p_inspect.add_argument("model")

    p_embed = sub.add_parser("embed")
    p_embed.add_argument("model")
    p_embed.add_argument("token_ids")

    p_ca = sub.add_parser("causal-attn")
    p_ca.add_argument("input_json")

    p_mha = sub.add_parser("mha")
    p_mha.add_argument("input_json")

    p_res = sub.add_parser("residual")
    p_res.add_argument("input_json")

    p_blk = sub.add_parser("block")
    p_blk.add_argument("input_json")

    p_logits = sub.add_parser("logits")
    p_logits.add_argument("model")
    p_logits.add_argument("token_ids")

    p_greedy = sub.add_parser("greedy")
    p_greedy.add_argument("model")
    p_greedy.add_argument("token_ids")
    p_greedy.add_argument("steps", type=int)

    p_sample = sub.add_parser("sample")
    p_sample.add_argument("model")
    p_sample.add_argument("token_ids")
    p_sample.add_argument("steps", type=int)
    p_sample.add_argument("--temp", type=float, default=1.0)
    p_sample.add_argument("--top-k", type=int, default=0)
    p_sample.add_argument("--seed", type=int, default=0)

    p_kv = sub.add_parser("kv-cache")
    p_kv.add_argument("model")
    p_kv.add_argument("token_ids")
    p_kv.add_argument("steps", type=int)

    p_gen = sub.add_parser("generate")
    p_gen.add_argument("model")
    p_gen.add_argument("vocab")
    p_gen.add_argument("prompt")
    p_gen.add_argument("steps", type=int)

    args = parser.parse_args(argv)
    cmd = args.command

    if cmd == "inspect":
        result = cmd_inspect(args.model)
    elif cmd == "embed":
        _meta, tensors = load_safetensors(args.model)
        result = embed_tokens(parse_token_ids(args.token_ids), tensors["wte.weight"], tensors["wpe.weight"])
    elif cmd == "causal-attn":
        with open(args.input_json, "r", encoding="utf-8") as f:
            data = json.load(f)
        result = causal_attention(data["q"], data["k"], data["v"])
    elif cmd == "mha":
        with open(args.input_json, "r", encoding="utf-8") as f:
            data = json.load(f)
        result = multi_head_attention(
            data["x"],
            data["n_head"],
            data["c_attn_w"],
            data["c_attn_b"],
            data["c_proj_w"],
            data["c_proj_b"],
        )
    elif cmd == "residual":
        with open(args.input_json, "r", encoding="utf-8") as f:
            data = json.load(f)
        result = residual_layernorm(
            data["x"], data["sublayer"], data["ln_w"], data["ln_b"], data.get("eps", 1e-5)
        )
    elif cmd == "block":
        with open(args.input_json, "r", encoding="utf-8") as f:
            data = json.load(f)
        result = transformer_block(data["x"], data["weights"], data["n_head"], data.get("eps", 1e-5))
    elif cmd == "logits":
        meta, tensors = load_safetensors(args.model)
        result = gpt2_logits(parse_token_ids(args.token_ids), meta, tensors)
    elif cmd == "greedy":
        meta, tensors = load_safetensors(args.model)
        result = greedy_decode(parse_token_ids(args.token_ids), args.steps, meta, tensors)
    elif cmd == "sample":
        meta, tensors = load_safetensors(args.model)
        result = sample_decode(
            parse_token_ids(args.token_ids),
            args.steps,
            args.temp,
            args.top_k,
            args.seed,
            meta,
            tensors,
        )
    elif cmd == "kv-cache":
        meta, tensors = load_safetensors(args.model)
        prompt_ids = parse_token_ids(args.token_ids)
        uncached = greedy_decode(prompt_ids, args.steps, meta, tensors)
        cached, cache_lengths, decode_steps = kv_cache_decode(prompt_ids, args.steps, meta, tensors)
        result = {
            "uncached": uncached,
            "cached": cached,
            "matches": uncached == cached,
            "prefill_tokens": len(prompt_ids),
            "decode_steps": decode_steps,
            "cache_lengths": cache_lengths,
        }
    elif cmd == "generate":
        result = generate_text(args.model, args.vocab, args.prompt, args.steps)
    else:
        print(f"Unknown command: {cmd}", file=sys.stderr)
        sys.exit(2)

    print(json.dumps(result))


if __name__ == "__main__":
    main()
