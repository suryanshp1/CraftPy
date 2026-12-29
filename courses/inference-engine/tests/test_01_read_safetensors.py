"""Stage 1 — Read safetensors: parse the 8-byte header length and JSON metadata."""

import struct

from harness import check, expect_eq
from ie_helpers import build_tiny_gpt2, parse_json_output, run_ok, write_safetensors


def test_inspect_mixed_dtypes_skips_metadata(tmp_path):
    path = tmp_path / "mixed.safetensors"
    write_safetensors(
        path,
        {
            "wte.weight": ("F32", [4, 2], struct.pack("<8f", *[0.0] * 8)),
            "scale": ("F16", [2], b"\x00\x3c\x00\x3c"),
            "ids": ("I32", [3], struct.pack("<3i", 1, 2, 3)),
        },
        metadata={"format": "pt", "n_head": "2"},
    )
    res = run_ok("inspect", path)
    data = parse_json_output(res.stdout, res.logs)
    check("__metadata__" not in data, "inspect output must exclude '__metadata__'.", res.logs)
    expect_eq(
        data,
        {
            "wte.weight": {"dtype": "F32", "shape": [4, 2]},
            "scale": {"dtype": "F16", "shape": [2]},
            "ids": {"dtype": "I32", "shape": [3]},
        },
        "inspected safetensors entries",
        res.logs,
    )


def test_inspect_tiny_gpt2(tmp_path):
    model_path, _meta, tensors = build_tiny_gpt2(tmp_path / "gpt2.safetensors", vocab_size=12, n_positions=8, n_embd=4, n_head=2, n_layer=2)
    res = run_ok("inspect", model_path)
    data = parse_json_output(res.stdout, res.logs)
    expect_eq(set(data.keys()), set(tensors.keys()), "GPT-2 tensor names", res.logs)
    expect_eq(data["wte.weight"], {"dtype": "F32", "shape": [12, 4]}, "wte.weight metadata", res.logs)
    expect_eq(data["wpe.weight"], {"dtype": "F32", "shape": [8, 4]}, "wpe.weight metadata", res.logs)
    expect_eq(data["h.0.attn.c_attn.weight"], {"dtype": "F32", "shape": [4, 12]}, "c_attn.weight metadata", res.logs)
    expect_eq(data["h.1.mlp.c_fc.weight"], {"dtype": "F32", "shape": [4, 16]}, "mlp.c_fc.weight metadata", res.logs)
    expect_eq(data["ln_f.bias"], {"dtype": "F32", "shape": [4]}, "ln_f.bias metadata", res.logs)
