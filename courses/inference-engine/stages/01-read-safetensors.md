---
order: 1
id: read-safetensors
title: Read safetensors
difficulty: very_easy
extension: base
estimate: 20
concepts:
- safetensors
- binary parsing
- struct
- IEEE-754 float32
test: test_01_read_safetensors.py
hints:
- 'Read the first 8 bytes and unpack the header length as an unsigned 64-bit little-endian integer: `struct.unpack(''<Q'',
  f.read(8))[0]`.'
- Safetensors reserves the optional `'__metadata__'` key inside the JSON header for model metadata strings
  — remove or skip it when printing tensor entries.
- "Core header parser:\n```python\nwith open(path, \"rb\") as f:\n    (header_len,) = struct.unpack(\"\
  <Q\", f.read(8))\n    header = json.loads(f.read(header_len).decode(\"utf-8\"))\nheader.pop(\"__metadata__\"\
  , None)\nout = {k: {\"dtype\": v[\"dtype\"], \"shape\": v[\"shape\"]} for k, v in header.items()}\n\
  ```"
ref_files:
- app/main.py
check:
  question: What does the causal mask prevent inside self-attention during autoregressive generation?
  options:
  - Dividing by zero during softmax
  - A token position from attending to future tokens ahead of it
  - Integer overflow in token IDs
  answer: 1
  explanation: Setting future attention logits to `-inf` ensures each token only attends to itself and
    earlier context.
---

Before a language model can generate a single token, your engine must read its weights off disk.
Modern open-weight models (GPT-2, Llama, Mistral, Qwen) ship in Hugging Face's **`.safetensors`**
format — a tiny, zero-code-execution binary format designed specifically to replace unsafe Python
pickles.

In this stage you parse a `.safetensors` header byte-for-byte using only Python's `struct` and
`json` modules.

## Your task

Implement the `inspect` subcommand:

```bash
python -m app.main inspect <model.safetensors>
```

Print a JSON object mapping every tensor name to its `dtype` and `shape`:

```json
{
  "wte.weight": {"dtype": "F32", "shape": [12, 4]},
  "wpe.weight": {"dtype": "F32", "shape": [8, 4]}
}
```

Exclude the optional `"__metadata__"` entry from the printed JSON.

## Binary layout of `.safetensors`

```
+-----------------------+---------------------------+-------------------------------+
|  Bytes 0..8 (8 bytes) | Bytes 8..(8 + N)          | Bytes (8 + N)..EOF            |
+-----------------------+---------------------------+-------------------------------+
|  header_len (u64 LE)  | UTF-8 JSON header         | Contiguous raw tensor buffers |
|  struct "<Q"          | (optional space padding)  | (offsets relative to here!)   |
+-----------------------+---------------------------+-------------------------------+
```

Inside the JSON header:

```json
{
  "__metadata__": {"n_layer": "2", "n_head": "2", "n_embd": "8"},
  "wte.weight": {
    "dtype": "F32",
    "shape": [12, 4],
    "data_offsets": [0, 192]
  }
}
```

- `data_offsets` is `[begin, end]` **relative to byte `8 + header_len`**, not byte `0`.
- For `F32`, each element is 4 bytes (little-endian IEEE-754 float, struct format `<f`), so
  `12 * 4 * 4 = 192` bytes.
- Real files often pad the JSON header with trailing spaces to an 8-byte boundary — `json.loads()`
  ignores trailing whitespace automatically.
- `"__metadata__"` is an optional string-to-string dictionary. Later stages read `n_layer`,
  `n_head`, and `eps` from it.

## Step by step

1. Open `model.safetensors` in binary mode (`"rb"`).
2. Read exactly 8 bytes and unpack `header_len` with `struct.unpack("<Q", raw)`.
3. Read `header_len` bytes, decode as UTF-8, and parse with `json.loads()`.
4. Validate that neither read was truncated (raise `ValueError` if short).
5. Pop or skip `"__metadata__"`, then build `{name: {"dtype": info["dtype"], "shape": info["shape"]}}`.
6. Print `json.dumps(result)` to stdout.

## Try it yourself

```bash
python -m app.main inspect path/to/gpt2.safetensors
```

## Run the tests

```bash
python tester.py
```

## Common mistakes

- **Using `">Q"` (big-endian) instead of `"<Q"` (little-endian)** — safetensors is always
  little-endian.
- **Forgetting to skip `"__metadata__"`** — it does not have `dtype` or `shape` fields, so
  indexing `info["dtype"]` on it raises `KeyError`.
- **Printing debug logs to stdout** — the tester parses stdout as JSON. Send debug messages to
  `sys.stderr`.
