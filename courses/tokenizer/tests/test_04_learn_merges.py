"""Stage 4 — Learn merges: train a BPE merge table up to target vocab_size."""

from harness import check, expect_eq
from tokenizer_helpers import parse_json_output, run_ok


def test_learns_expected_merges(tmp_path):
    corpus = tmp_path / "corpus.txt"
    corpus.write_text("aaabdaaabac", encoding="utf-8")

    res = run_ok("train", "259", str(corpus))
    data = parse_json_output(res.stdout, res.logs)

    check(isinstance(data, dict), "Expected JSON object with 'merges' and 'vocab_size'.", res.logs)
    check("merges" in data and "vocab_size" in data, f"Missing keys in JSON output: {data}", res.logs)

    # 'a'=97, 'b'=98, 'c'=99, 'd'=100
    # "aaabdaaabac" -> [97,97,97,98,100,97,97,97,98,97,99]
    # 1. (97, 97) appears 4 times (overlapping count: aa at 0,1,5,6) -> 256
    #    after merge -> [256,97,98,100,256,97,98,97,99]
    # 2. (256, 97) appears 2 times -> 257
    #    after merge -> [257,98,100,257,98,97,99]
    # 3. (257, 98) appears 2 times -> 258
    #    after merge -> [258,100,258,97,99]
    expected_merges = [
        [97, 97, 256],
        [256, 97, 257],
        [257, 98, 258],
    ]
    expect_eq(data["merges"], expected_merges, "learned merges", res.logs)
    expect_eq(data["vocab_size"], 259, "vocab_size", res.logs)


def test_stops_early_when_corpus_exhausted(tmp_path):
    corpus = tmp_path / "tiny.txt"
    corpus.write_text("ab", encoding="utf-8")

    res = run_ok("train", "260", str(corpus))
    data = parse_json_output(res.stdout, res.logs)
    expect_eq(data["merges"], [[97, 98, 256]], "early-stopped merges", res.logs)
    expect_eq(data["vocab_size"], 257, "actual vocab_size when stopping early", res.logs)


def test_no_merges_when_vocab_size_is_256(tmp_path):
    corpus = tmp_path / "corpus.txt"
    corpus.write_text("hello world", encoding="utf-8")

    res = run_ok("train", "256", str(corpus))
    data = parse_json_output(res.stdout, res.logs)
    expect_eq(data["merges"], [], "merges for vocab_size=256", res.logs)
    expect_eq(data["vocab_size"], 256, "vocab_size", res.logs)
