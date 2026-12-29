"""Reference solution for Build your own Tokenizer (all 8 stages).

Uses Python standard library only.
"""

from __future__ import annotations

import json
import re
import sys

# Stdlib `re` equivalent of GPT-2's pre-tokenization pattern.
# Real GPT-2 uses the third-party `regex` package for `\p{L}` and `\p{N}`:
#   '(?:[sdmt]|ll|ve|re)| ?\p{L}+| ?\p{N}+| ?[^\s\p{L}\p{N}]+|\s+(?!\S)|\s+
# In stdlib `re`:
#   [^\W\d_]     matches Unicode letters (similar to \p{L})
#   \d           matches Unicode digits (similar to \p{N})
#   (?:[^\s\w]|_) matches non-whitespace non-alphanumeric chars including '_'
GPT2_SPLIT_RE = re.compile(
    r"'(?:[sdmt]|ll|ve|re)| ?[^\W\d_]+| ?\d+| ?(?:[^\s\w]|_)+|\s+(?!\S)|\s+"
)


def text_to_bytes(text: str) -> list[int]:
    return list(text.encode("utf-8"))


def parse_ids(raw: str) -> list[int]:
    stripped = raw.strip()
    if not stripped:
        return []
    if stripped.startswith("["):
        data = json.loads(stripped)
        if not isinstance(data, list):
            raise ValueError("Expected a JSON list of integers")
        return [int(x) for x in data]
    return [int(tok) for tok in stripped.split()]


def count_pairs(ids: list[int]) -> dict[tuple[int, int], int]:
    counts: dict[tuple[int, int], int] = {}
    for a, b in zip(ids, ids[1:]):
        pair = (a, b)
        counts[pair] = counts.get(pair, 0) + 1
    return counts


def top_pair(ids: list[int]) -> tuple[int, int, int] | None:
    counts = count_pairs(ids)
    if not counts:
        return None
    # Python dicts preserve insertion order, so max() breaks ties by first appearance.
    best_pair, best_count = max(counts.items(), key=lambda item: item[1])
    return best_pair[0], best_pair[1], best_count


def merge_pair(ids: list[int], a_id: int, b_id: int, new_id: int) -> list[int]:
    out: list[int] = []
    i = 0
    n = len(ids)
    while i < n:
        if i + 1 < n and ids[i] == a_id and ids[i + 1] == b_id:
            out.append(new_id)
            i += 2
        else:
            out.append(ids[i])
            i += 1
    return out


def train_bpe(text: str, vocab_size: int) -> tuple[list[list[int]], int]:
    if vocab_size < 256:
        raise ValueError(f"vocab_size must be at least 256, got {vocab_size}")
    ids = text_to_bytes(text)
    merges: list[list[int]] = []
    num_merges = vocab_size - 256
    for i in range(num_merges):
        best = top_pair(ids)
        if best is None:
            break
        a, b, _count = best
        new_id = 256 + i
        ids = merge_pair(ids, a, b, new_id)
        merges.append([a, b, new_id])
    return merges, 256 + len(merges)


def load_merges_json(path: str) -> list[list[int]]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data["merges"]


def encode_bpe(text: str, merges: list[list[int]]) -> list[int]:
    ids = text_to_bytes(text)
    merge_map: dict[tuple[int, int], tuple[int, int]] = {}
    for rank, (a, b, new_id) in enumerate(merges):
        merge_map[(a, b)] = (rank, new_id)

    while len(ids) >= 2:
        counts = count_pairs(ids)
        best = min(counts, key=lambda p: merge_map[p][0] if p in merge_map else float("inf"))
        if best not in merge_map:
            break
        _rank, new_id = merge_map[best]
        ids = merge_pair(ids, best[0], best[1], new_id)
    return ids


def decode_bpe(ids: list[int], merges: list[list[int]]) -> str:
    vocab: dict[int, bytes] = {i: bytes([i]) for i in range(256)}
    for a, b, new_id in merges:
        vocab[new_id] = vocab[a] + vocab[b]
    raw = b"".join(vocab[i] for i in ids)
    return raw.decode("utf-8", errors="replace")


def split_gpt2(text: str) -> list[str]:
    return GPT2_SPLIT_RE.findall(text)


def bytes_to_unicode() -> dict[int, str]:
    """GPT-2's invertible mapping from raw bytes (0..255) to printable Unicode chars."""
    bs = (
        list(range(ord("!"), ord("~") + 1))
        + list(range(ord("¡"), ord("¬") + 1))
        + list(range(ord("®"), ord("ÿ") + 1))
    )
    cs = bs[:]
    n = 0
    for b in range(256):
        if b not in bs:
            bs.append(b)
            cs.append(256 + n)
            n += 1
    return dict(zip(bs, (chr(c) for c in cs)))


def load_bpe_merges(path: str) -> dict[tuple[str, str], int]:
    ranks: dict[tuple[str, str], int] = {}
    with open(path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()
    if lines and lines[0].startswith("#version:"):
        lines = lines[1:]
    for line in lines:
        line = line.strip()
        if not line:
            continue
        parts = line.split(" ")
        if len(parts) == 2:
            ranks[(parts[0], parts[1])] = len(ranks)
    return ranks


def merge_symbol_pair(word: list[str], first: str, second: str) -> list[str]:
    out: list[str] = []
    i = 0
    n = len(word)
    while i < n:
        if i + 1 < n and word[i] == first and word[i + 1] == second:
            out.append(first + second)
            i += 2
        else:
            out.append(word[i])
            i += 1
    return out


def bpe_word(symbols: list[str], ranks: dict[tuple[str, str], int]) -> list[str]:
    word = list(symbols)
    while len(word) >= 2:
        pairs = list(zip(word, word[1:]))
        best = min(pairs, key=lambda p: ranks.get(p, float("inf")))
        if best not in ranks:
            break
        word = merge_symbol_pair(word, best[0], best[1])
    return word


def gpt2_encode(text: str, vocab_path: str, merges_path: str) -> list[int]:
    with open(vocab_path, "r", encoding="utf-8") as f:
        vocab: dict[str, int] = json.load(f)
    ranks = load_bpe_merges(merges_path)
    byte_encoder = bytes_to_unicode()
    out: list[int] = []
    for chunk in split_gpt2(text):
        symbols = [byte_encoder[b] for b in chunk.encode("utf-8")]
        for token in bpe_word(symbols, ranks):
            out.append(vocab[token])
    return out


def main() -> None:
    if len(sys.argv) < 2:
        print(
            "Usage: python -m app.main <bytes|top-pair|merge|train|encode|decode|split|gpt2-encode> ...",
            file=sys.stderr,
        )
        sys.exit(2)

    cmd = sys.argv[1]

    if cmd == "bytes":
        if len(sys.argv) < 3:
            print("Usage: python -m app.main bytes <text>", file=sys.stderr)
            sys.exit(2)
        print(" ".join(str(b) for b in text_to_bytes(sys.argv[2])))
        return

    if cmd == "top-pair":
        if len(sys.argv) > 2:
            ids = parse_ids(" ".join(sys.argv[2:]))
        else:
            ids = parse_ids(sys.stdin.read())
        best = top_pair(ids)
        if best is not None:
            print(f"{best[0]} {best[1]} {best[2]}")
        return

    if cmd == "merge":
        if len(sys.argv) < 5:
            print("Usage: python -m app.main merge <a_id> <b_id> <new_id>", file=sys.stderr)
            sys.exit(2)
        a_id, b_id, new_id = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
        ids = parse_ids(sys.stdin.read())
        print(" ".join(str(x) for x in merge_pair(ids, a_id, b_id, new_id)))
        return

    if cmd == "train":
        if len(sys.argv) < 4:
            print("Usage: python -m app.main train <vocab_size> <file>", file=sys.stderr)
            sys.exit(2)
        vocab_size = int(sys.argv[2])
        with open(sys.argv[3], "r", encoding="utf-8") as f:
            text = f.read()
        merges, actual_vocab_size = train_bpe(text, vocab_size)
        print(json.dumps({"merges": merges, "vocab_size": actual_vocab_size}))
        return

    if cmd == "encode":
        if len(sys.argv) < 4:
            print("Usage: python -m app.main encode <merges.json> <text>", file=sys.stderr)
            sys.exit(2)
        merges = load_merges_json(sys.argv[2])
        print(" ".join(str(x) for x in encode_bpe(sys.argv[3], merges)))
        return

    if cmd == "decode":
        if len(sys.argv) < 3:
            print("Usage: python -m app.main decode <merges.json> <ids...>", file=sys.stderr)
            sys.exit(2)
        merges = load_merges_json(sys.argv[2])
        ids = [int(x) for x in sys.argv[3:]]
        decoded = decode_bpe(ids, merges)
        sys.stdout.buffer.write(decoded.encode("utf-8"))
        sys.stdout.buffer.flush()
        return

    if cmd == "split":
        if len(sys.argv) < 3:
            print("Usage: python -m app.main split <text>", file=sys.stderr)
            sys.exit(2)
        payload = json.dumps(split_gpt2(sys.argv[2]), ensure_ascii=False)
        sys.stdout.buffer.write((payload + "\n").encode("utf-8"))
        sys.stdout.buffer.flush()
        return

    if cmd == "gpt2-encode":
        if len(sys.argv) < 5:
            print(
                "Usage: python -m app.main gpt2-encode <vocab.json> <merges.bpe> <text>",
                file=sys.stderr,
            )
            sys.exit(2)
        ids = gpt2_encode(sys.argv[4], sys.argv[2], sys.argv[3])
        print(" ".join(str(x) for x in ids))
        return

    print(f"Unknown command: {cmd}", file=sys.stderr)
    sys.exit(2)


if __name__ == "__main__":
    main()
